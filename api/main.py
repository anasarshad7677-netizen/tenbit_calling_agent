from __future__ import annotations

import asyncio
import base64
import csv
import io
import json
import wave
from pathlib import Path
from typing import Any

import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from kokoro_onnx import Kokoro

from voice.pipeline import CallingAgent

BASE_DIR = Path(__file__).resolve().parent.parent
UI_DIR = BASE_DIR / "ui"
BOOKINGS_CSV = BASE_DIR / "data" / "bookings.csv"

app = FastAPI(title="TenBitFlow Calling Agent API")

if UI_DIR.exists():
    app.mount("/ui", StaticFiles(directory=str(UI_DIR)), name="ui")

# Load Kokoro-82M (same female af_heart voice as LiveKit call) once at startup
_kokoro = Kokoro(
    str(BASE_DIR / "models" / "kokoro-v1.0.onnx"),
    str(BASE_DIR / "models" / "voices-v1.0.bin"),
)


def _synth_kokoro_b64(text: str, voice: str = "af_heart", speed: float = 1.06) -> str:
    clean = (text or "").strip()
    if not clean:
        return ""
    samples, sr = _kokoro.create(clean, voice=voice, speed=speed, lang="en-us")
    samples = np.asarray(samples, dtype=np.float32)

    if samples.size:
        # Blend RMS and peak normalization so short replies don't jump in loudness
        rms = float(np.sqrt(np.mean(np.square(samples))))
        peak = float(np.max(np.abs(samples)))
        target_rms = 0.14
        gain = (target_rms / rms) if rms > 1e-4 else 1.0
        if peak * gain > 0.85:
            gain = 0.85 / peak
        samples = np.clip(samples * gain, -1.0, 1.0)

    pcm_int16 = (samples * 32767.0).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm_int16.tobytes())
    return base64.b64encode(buf.getvalue()).decode("ascii")


@app.get("/")
def serve_ui() -> FileResponse:
    return FileResponse(str(UI_DIR / "index.html"))


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "agent": "tenbitflow-inbound", "number": "+14154176241"}


@app.get("/api/bookings")
def list_bookings() -> JSONResponse:
    if not BOOKINGS_CSV.exists():
        return JSONResponse({"bookings": []})
    rows: list[dict[str, str]] = []
    with BOOKINGS_CSV.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            rows.append({k: (v or "") for k, v in row.items()})
    return JSONResponse({"bookings": rows[-25:]})


def _lead_payload(agent: CallingAgent) -> dict[str, Any]:
    lead = dict(getattr(agent, "lead", {}) or {})
    lead["saved"] = bool(getattr(agent, "_booking_saved", False))
    return lead


async def _send_session_greeting(
    websocket: WebSocket, agent: CallingAgent, msg_type: str = "greeting"
) -> None:
    greeting = await asyncio.to_thread(agent.start_call)
    greeting_audio = await asyncio.to_thread(_synth_kokoro_b64, greeting)
    await websocket.send_text(
        json.dumps(
            {
                "type": msg_type,
                "reply": greeting,
                "audio_b64": greeting_audio,
                "lead": _lead_payload(agent),
            }
        )
    )


@app.websocket("/ws/voice")
async def ws_voice(websocket: WebSocket) -> None:
    await websocket.accept()
    agent = CallingAgent()
    await _send_session_greeting(websocket, agent, "greeting")

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                msg = json.loads(raw or "{}")
            except json.JSONDecodeError:
                continue

            if not isinstance(msg, dict):
                continue

            msg_type = msg.get("type", "turn")

            if msg_type == "reset":
                await asyncio.to_thread(agent.close)
                agent = CallingAgent()
                await _send_session_greeting(websocket, agent, "reset")
                continue

            user_text = str(msg.get("text") or "").strip()
            if not user_text:
                continue

            reply = await asyncio.to_thread(agent.handle_user_turn, user_text)
            audio_b64 = await asyncio.to_thread(_synth_kokoro_b64, reply)
            await websocket.send_text(
                json.dumps(
                    {
                        "type": "reply",
                        "reply": reply,
                        "audio_b64": audio_b64,
                        "lead": _lead_payload(agent),
                    }
                )
            )
    except WebSocketDisconnect:
        pass
    finally:
        await asyncio.to_thread(agent.close)