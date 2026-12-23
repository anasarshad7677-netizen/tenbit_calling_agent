from __future__ import annotations

import asyncio
from pathlib import Path
from dotenv import load_dotenv
import numpy as np

from livekit import agents, rtc
from livekit.agents import Agent, AgentSession
from livekit.agents.stt import STT, STTCapabilities, SpeechEvent, SpeechEventType, SpeechData
from livekit.agents.tts import TTS, TTSCapabilities, ChunkedStream
from livekit.agents.types import APIConnectOptions, DEFAULT_API_CONNECT_OPTIONS
from livekit.agents.utils import AudioBuffer
from livekit.plugins import silero

from faster_whisper import WhisperModel
from kokoro_onnx import Kokoro

ENV_PATH = Path(__file__).resolve().parent / ".venv" / "config" / ".env"
load_dotenv(ENV_PATH)

from voice.pipeline import CallingAgent

WHISPER_PROMPT = (
    "TenBitFlow, Activity, Attendance, Dashboard, Management System, "
    "Productive Timer, Project, payroll, salary, leave, idle time, demo, callback."
)


class LocalWhisperSTT(STT):
    def __init__(self, model_name: str = "base.en") -> None:
        super().__init__(
            capabilities=STTCapabilities(streaming=False, interim_results=False)
        )
        self._model = WhisperModel(model_name, device="cpu", compute_type="int8")

    async def _recognize_impl(
        self,
        buffer: AudioBuffer,
        *,
        language=None,
        conn_options: APIConnectOptions = DEFAULT_API_CONNECT_OPTIONS,
    ) -> SpeechEvent:
        frame = rtc.combine_audio_frames(buffer)
        pcm = np.frombuffer(frame.data, dtype=np.int16).astype(np.float32) / 32768.0

        def _run() -> str:
            segments, _ = self._model.transcribe(
                pcm,
                beam_size=1,
                initial_prompt=WHISPER_PROMPT,
                vad_filter=True,
            )
            return " ".join(s.text.strip() for s in segments).strip()

        text = await asyncio.to_thread(_run)
        return SpeechEvent(
            type=SpeechEventType.FINAL_TRANSCRIPT,
            alternatives=[SpeechData(text=text, language="en")],
        )


class LocalKokoroTTS(TTS):
    def __init__(
        self,
        model_path: str = "models/kokoro-v1.0.onnx",
        voices_path: str = "models/voices-v1.0.bin",
        voice: str = "af_heart",
        speed: float = 1.06,
    ) -> None:
        super().__init__(
            capabilities=TTSCapabilities(streaming=False),
            sample_rate=24000,
            num_channels=1,
        )
        self._kokoro = Kokoro(model_path, voices_path)
        self._voice = voice
        self._speed = speed

    def synthesize(
        self,
        text: str,
        *,
        conn_options: APIConnectOptions = DEFAULT_API_CONNECT_OPTIONS,
    ) -> ChunkedStream:
        return _KokoroChunkedStream(
            tts=self,
            input_text=text,
            kokoro=self._kokoro,
            voice=self._voice,
            speed=self._speed,
            conn_options=conn_options,
        )


class _KokoroChunkedStream(ChunkedStream):
    def __init__(
        self,
        *,
        tts: TTS,
        input_text: str,
        kokoro: Kokoro,
        voice: str,
        speed: float,
        conn_options: APIConnectOptions,
    ):
        super().__init__(tts=tts, input_text=input_text, conn_options=conn_options)
        self._kokoro = kokoro
        self._voice = voice
        self._speed = speed

    async def _run(self, output_emitter) -> None:
        text = self._input_text.strip()
        if not text:
            return
        samples, sr = await asyncio.to_thread(
            self._kokoro.create, text, voice=self._voice, speed=self._speed, lang="en-us"
        )
        pcm_int16 = (np.clip(samples, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes()
        output_emitter.initialize(
            request_id="kokoro-tts",
            sample_rate=sr,
            num_channels=1,
            mime_type="audio/pcm",
        )
        output_emitter.push(pcm_int16)
        output_emitter.flush()


class TenBitFlowVoiceAgent(Agent):
    def __init__(self, core: CallingAgent) -> None:
        self.core = core
        super().__init__(
            instructions="You are a helpful phone agent for TenBitFlow."
        )


server = agents.AgentServer()


@server.rtc_session(agent_name="tenbitflow-inbound")
async def entrypoint(ctx: agents.JobContext):
    core = CallingAgent()
    greeting = core.start_call()
    active = True
    pending_tasks: set[asyncio.Task] = set()

    session = AgentSession(
        vad=silero.VAD.load(),
        stt=LocalWhisperSTT("base.en"),
        tts=LocalKokoroTTS(),
    )

    @session.on("close")
    def on_close(_ev):
        nonlocal active
        active = False
        for t in list(pending_tasks):
            t.cancel()

    say_lock = asyncio.Lock()
    last_spoken_text = ""

    async def _safe_say(text: str) -> None:
        nonlocal last_spoken_text
        if not active or not text:
            return
        async with say_lock:
            if not active:
                return
            last_spoken_text = text.strip().lower()
            try:
                await session.say(text, allow_interruptions=False)
            except Exception as exc:
                print(f"[LK] Say error: {exc}")

    @session.on("user_input_transcribed")
    def on_user_input(ev):
        if not active or not getattr(ev, "is_final", False):
            return
        user_text = (ev.transcript or "").strip()
        if not user_text:
            return
        low = user_text.lower().strip(" .,!?")
        # Ignore echo/noise fragments during demo
        if low in ("and all", "for your", "the mall", "moment", "uh", "um") or len(low) < 3:
            print(f"[LK] Ignored noise/fragment: {user_text}")
            return

        async def _reply():
            try:
                prev_name = core.lead.get("name")
                reply_text = await asyncio.to_thread(core.handle_user_turn, user_text)
                # Guard against accidental noise overwriting a real name
                if prev_name is None and core.lead.get("name") in ("And All", "Moment", "Amadam", "Pompa Gantt"):
                    core.lead["name"] = None
                if not active or not reply_text:
                    return
                print(f"[LK] Caller: {user_text}")
                print(f"[LK] Agent : {reply_text}")
                print(f"[LK] Lead  : {core.lead}")
                await _safe_say(reply_text)
            except asyncio.CancelledError:
                pass
            except Exception as exc:
                print(f"[LK] Reply error: {exc}")

        task = asyncio.create_task(_reply())
        pending_tasks.add(task)
        task.add_done_callback(pending_tasks.discard)

    await session.start(room=ctx.room, agent=TenBitFlowVoiceAgent(core))
    if active:
        await _safe_say(greeting)


if __name__ == "__main__":
    agents.cli.run_app(server)

