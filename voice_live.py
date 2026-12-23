from __future__ import annotations

import os
import queue
import re
import threading
import time

os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

import numpy as np
import sounddevice as sd
import torch
from faster_whisper import WhisperModel
from kokoro_onnx import Kokoro
from silero_vad import load_silero_vad

from voice.pipeline import CallingAgent

SAMPLE_RATE = 16000
CHUNK_SIZE = 512
NORMAL_SILENCE_SEC = 0.85
EXTENDED_SILENCE_SEC = 1.6
VAD_THRESHOLD = 0.72
MIN_SPEECH_SEC = 0.75
POST_TTS_COOLDOWN_SEC = 0.45

WHISPER_PROMPT = (
    "TenBitFlow, Activity, Attendance, Dashboard, Management System, "
    "Productive Timer, Project, payroll, salary, leave, idle time, demo, callback."
)

print("[INIT] Loading Silero VAD (ONNX)...")
vad_model = load_silero_vad(onnx=True)

print("[INIT] Loading Faster-Whisper (base.en)...")
whisper = WhisperModel("base.en", device="cpu", compute_type="int8")

print("[INIT] Loading Kokoro-82M...")
kokoro = Kokoro(
    "models/kokoro-v1.0.onnx",
    "models/voices-v1.0.bin",
)

print("[INIT] Initializing TenBitFlow CallingAgent...")
agent = CallingAgent()

audio_q: queue.Queue[np.ndarray] = queue.Queue()
turn_q: queue.Queue[tuple[int, str, float]] = queue.Queue()
tts_q: queue.Queue[tuple[int, str]] = queue.Queue()
print_lock = threading.Lock()
shutdown_event = threading.Event()
is_speaking = threading.Event()
last_tts_end = 0.0


def log(msg: str) -> None:
    with print_lock:
        print(msg, flush=True)


def clear_audio_queue() -> None:
    while not audio_q.empty():
        try:
            audio_q.get_nowait()
        except queue.Empty:
            break


def audio_callback(indata, frames, time_info, status):
    if is_speaking.is_set():
        return
    if (time.monotonic() - last_tts_end) < POST_TTS_COOLDOWN_SEC:
        return
    audio_q.put(indata[:, 0].copy())


def llm_worker() -> None:
    while not shutdown_event.is_set():
        try:
            turn_id, user_text, t_stt_done = turn_q.get(timeout=0.2)
        except queue.Empty:
            continue

        try:
            first_sentence_time = None
            full_reply_parts: list[str] = []

            for sentence in agent.handle_user_turn_stream(user_text):
                if shutdown_event.is_set():
                    break
                if first_sentence_time is None:
                    first_sentence_time = time.perf_counter() - t_stt_done
                full_reply_parts.append(sentence)
                tts_q.put((turn_id, sentence))

            t_done = time.perf_counter()
            ttfa = f"{first_sentence_time:.2f}s" if first_sentence_time is not None else "n/a"
            log(
                f"[TURN #{turn_id}] FirstSentence={ttfa} | TotalLLM={t_done - t_stt_done:.2f}s\n"
                f"Agent (#{turn_id}): {' '.join(full_reply_parts)}\n"
                f"[LEAD STATE] {agent.lead}\n"
            )
        except Exception as exc:
            log(f"[LLM ERROR #{turn_id}] {exc}")
        finally:
            turn_q.task_done()


def tts_worker() -> None:
    global last_tts_end
    while not shutdown_event.is_set():
        try:
            turn_id, sentence = tts_q.get(timeout=0.2)
        except queue.Empty:
            continue

        if not sentence.strip():
            tts_q.task_done()
            continue

        is_speaking.set()
        clear_audio_queue()
        try:
            t_tts = time.perf_counter()
            samples, sr = kokoro.create(sentence, voice="af_heart", speed=1.06, lang="en-us")
            log(f"[TIMING #{turn_id}] TTS_chunk={time.perf_counter() - t_tts:.2f}s ({len(sentence)} chars)")
            slice_size = int(sr * 0.1)
            with sd.OutputStream(samplerate=sr, channels=1, dtype="float32") as out:
                for i in range(0, len(samples), slice_size):
                    if shutdown_event.is_set():
                        break
                    out.write(samples[i : i + slice_size].reshape(-1, 1))
        except Exception as exc:
            log(f"[TTS ERROR #{turn_id}] {exc}")
        finally:
            clear_audio_queue()
            last_tts_end = time.monotonic()
            # Keep mic muted if another sentence for this turn is already queued
            if tts_q.empty():
                is_speaking.clear()
            tts_q.task_done()


def looks_incomplete(text: str) -> bool:
    t = text.lower().strip()
    return bool(re.search(r"\b(?:my name is|is|and|or|so|to|from|the|a|my|number)\s*$", t))


def main():
    threading.Thread(target=llm_worker, daemon=True).start()
    threading.Thread(target=tts_worker, daemon=True).start()

    greeting = agent.start_call()
    log(f"\nAgent (#0): {greeting}\n")
    is_speaking.set()
    tts_q.put((0, greeting))

    speech_buffer: list[np.ndarray] = []
    in_speech = False
    last_voice_time = 0.0
    pending_text = ""
    turn_counter = 0

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        blocksize=CHUNK_SIZE,
        callback=audio_callback,
    ):
        log("[LIVE] Listening... (Half-duplex echo guard ON. Ctrl+C to exit.)")
        while True:
            if is_speaking.is_set() or (time.monotonic() - last_tts_end) < POST_TTS_COOLDOWN_SEC:
                speech_buffer.clear()
                in_speech = False
                pending_text = ""
                time.sleep(0.05)
                continue

            try:
                chunk = audio_q.get(timeout=0.1)
            except queue.Empty:
                continue

            prob = vad_model(torch.from_numpy(chunk), SAMPLE_RATE).item()

            if prob >= VAD_THRESHOLD:
                in_speech = True
                last_voice_time = time.time()
                speech_buffer.append(chunk)
            elif in_speech:
                speech_buffer.append(chunk)
                silence_needed = EXTENDED_SILENCE_SEC if looks_incomplete(pending_text) else NORMAL_SILENCE_SEC
                if time.time() - last_voice_time >= silence_needed:
                    in_speech = False
                    audio_data = np.concatenate(speech_buffer)
                    speech_buffer.clear()

                    if len(audio_data) < int(SAMPLE_RATE * MIN_SPEECH_SEC):
                        continue

                    t0 = time.perf_counter()
                    segments, _ = whisper.transcribe(
                        audio_data,
                        beam_size=1,
                        initial_prompt=WHISPER_PROMPT,
                        vad_filter=True,
                    )
                    user_text = " ".join(seg.text.strip() for seg in segments).strip()
                    t1 = time.perf_counter()
                    if not user_text:
                        continue

                    turn_counter += 1
                    log(f"You (#{turn_counter}): {user_text} [STT={t1 - t0:.2f}s | queued]")
                    turn_q.put((turn_counter, user_text, t1))
                    pending_text = ""


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        shutdown_event.set()
        log("\n[EXIT] Call ended.")
