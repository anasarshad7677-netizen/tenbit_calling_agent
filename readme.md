# TenBitFlow AI Calling Agent

A real-time, voice-based inbound AI calling agent and lead-booking system built for **TenBitFlow**. It answers caller questions across six product modules using Retrieval-Augmented Generation (RAG) and a local LLM, handles live audio conversations via both **LiveKit telephony (`+1 415 417 6241`)** and a **browser-based call simulator**, and logs confirmed demo bookings directly to `data/bookings.csv`.

---

## Features

- **Real-Time Voice Pipeline:** Powered by **Faster-Whisper (`base.en`)** for speech-to-text, **Silero VAD** for voice activity detection, **Ollama (`qwen2.5:3b`)** for grounded reasoning, and **Kokoro-82M (`af_heart`)** for natural neural text-to-speech.
- **Balanced TTS Audio:** Applies RMS-guided gain normalization with a `0.85` peak ceiling in `api/main.py` so short confirmations and full answers maintain consistent loudness across turns.
- **Dual Deployment Modes:**
  - **Browser Call Simulator & Catalog (`ui/index.html`):** Simulated phone interface served by FastAPI/Uvicorn over WebSockets (`/ws/voice`) with ringing state, live call timer, mute/speaker controls, echo-guard mic pausing, live lead pills, and `localStorage` call history.
  - **Inbound Telephony (`livekit_agent.py`):** LiveKit worker (`tenbitflow-inbound`) for real inbound phone calls.
- **Deterministic Lead-Booking State Machine:** Captures **Name**, **Product**, **Contact** (phone numbers via voice with spoken-word-to-digit normalization, emails via chat input to avoid STT drift), and **Preferred Time**, confirming details before saving to CSV.
- **Product Q&A via RAG:** Grounded responses covering TenBitFlow's six modules:
  1. Activity Tracking
  2. Attendance
  3. Dashboard (Manager Dashboard)
  4. Management System (including Payroll / Salary)
  5. Productive Timer
  6. Project

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend & API** | Python, FastAPI, Uvicorn, WebSockets, `httpx`, NumPy |
| **Speech & Voice** | LiveKit Agents, Kokoro-82M (`kokoro-onnx`), Faster-Whisper (`base.en`), Silero VAD (ONNX) |
| **LLM & RAG** | Ollama (`qwen2.5:3b`), Local RAG Retriever |
| **Frontend** | HTML, CSS, JavaScript (`ui/index.html`) |
| **Persistence** | CSV (`data/bookings.csv`), Browser `localStorage` |

---

## Project Structure

```text
E:\Calling_Agent\
├── api/
│   └── main.py              # FastAPI server, /ws/voice WebSocket bridge, Kokoro RMS TTS
├── data/
│   └── bookings.csv         # Persisted demo bookings (gitignored)
├── models/                  # Local ONNX & voice binaries (gitignored)
│   ├── kokoro-v1.0.onnx
│   └── voices-v1.0.bin
├── rag/
│   └── retriever.py         # Product context retrieval for voice prompts
├── tools/
│   └── booking_sheet.py     # CSV booking writer
├── ui/
│   └── index.html           # Browser call simulator, transcript & call catalog
├── voice/
│   ├── pipeline.py          # CallingAgent state machine, digit/email parsing, Ollama stream
│   └── prompts.py           # System prompts, greeting, client config
├── livekit_agent.py         # LiveKit inbound telephony worker
└── README.md
```

---

## Setup & Installation

### 1. Prerequisites
- **Python** with an isolated virtual environment (`.venv`)
- **Ollama** installed and running locally with `qwen2.5:3b` pulled:
  ```powershell
  ollama pull qwen2.5:3b
  ```
- **Kokoro-82M model files** placed under `models/`:
  - `models/kokoro-v1.0.onnx`
  - `models/voices-v1.0.bin`

### 2. Activate Environment
```powershell
cd E:\Calling_Agent
.\.venv\Scripts\Activate.ps1
```

---

## Running the Project

### Option A: Browser Call UI & FastAPI Backend
Start the server (keep Ollama running in the background):
```powershell
cd E:\Calling_Agent
.\.venv\Scripts\Activate.ps1
uvicorn api.main:app --host 127.0.0.1 --port 8001
```
Open **`http://127.0.0.1:8001/`** in your browser (`Ctrl+F5` to hard-refresh).

### Option B: LiveKit Inbound Telephony Worker
In a second PowerShell window with `.venv` active (and LiveKit credentials loaded):
```powershell
cd E:\Calling_Agent
.\.venv\Scripts\Activate.ps1
python .\livekit_agent.py dev
```

---

## API Endpoints

| Endpoint | Method / Protocol | Description |
| :--- | :--- | :--- |
| `/` | `GET` | Serves the Call Simulator & Catalog UI (`ui/index.html`) |
| `/health` | `GET` | Returns server status, agent name, and inbound number |
| `/api/bookings` | `GET` | Returns the last 25 booking records from `data/bookings.csv` |
| `/ws/voice` | `WebSocket` | Real-time bidirectional voice/chat turn handler (`greeting`, `turn`, `reset`, `reply`) |

---

## Booking Flow & Hybrid Input

To keep voice calls accurate and avoid speech-to-text transcription errors:
- **Phone Numbers:** Spoken digits (including words like `"zero"`, `"oh"`, `"double"`, `"triple"`, and `"to"`/`"two"`) are parsed and buffered only once the caller is inside booking mode with a captured Name and Product.
- **Email Addresses:** Typed directly in the browser chat input while connected on a call; if a caller asks about providing an email over voice, the agent prompts them to send it via chat.
- **Confirmation:** Once all four fields (`name`, `product`, `contact`, `preferred_time`) are captured, the agent reads them back and writes to `data/bookings.csv` only after explicit confirmation.

---

## Verification & Smoke Checks

```powershell
python -m py_compile api\main.py voice\pipeline.py livekit_agent.py
Invoke-WebRequest [http://127.0.0.1:8001/health](http://127.0.0.1:8001/health)
Get-Content data\bookings.csv | Select-Object -Last 5
```

---

## Known Limitations

- Running STT (`base.en`), TTS (Kokoro-82M), and VAD on **CPU** on Windows introduces noticeable turn latency compared to GPU inference.
- Browser `SpeechRecognition` requires echo-guard pausing (`400ms` cooldown after audio playback) to avoid picking up trailing TTS audio.
- Large model binaries (`*.onnx`, `*.bin`), `.venv/`, `.env`, and `data/bookings.csv` are excluded from version control via `.gitignore`.