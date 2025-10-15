# Meeting Summarizer (Demo)

This is a minimal, production-aware demo project that transcribes meeting audio using OpenAI Whisper and summarizes the transcript into a short summary, decisions, and action items using an LLM.

## Features
- Upload audio via a simple frontend
- Backend transcribes using OpenAI Whisper
- LLM generates structured JSON summary and action items
- Simple, self-contained code you can run locally

## Requirements
- Python 3.10+
- OpenAI API key with access to Whisper and Chat API

## Setup (local)
1. Clone repository or extract zip.
2. Set your OpenAI API key:
   ```bash
   export OPENAI_API_KEY="your_api_key_here"
   ```
   On Windows (Powershell):
   ```powershell
   setx OPENAI_API_KEY "your_api_key_here"
   ```
3. Create virtual environment and install:
   ```bash
   python -m venv venv
   source venv/bin/activate   # on Windows: venv\Scripts\activate
   pip install -r backend/requirements.txt
   ```
4. Start the server:
   ```bash
   cd backend
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```
5. Open `http://localhost:8000/` in your browser to access the demo UI.

## Notes & Tips
- The backend uses `openai` Python SDK — ensure it is up-to-date and compatible with the API calls in `backend/main.py`.
- If your installed OpenAI SDK has different method names (e.g., `openai.Audio.transcribe` vs `openai.Audio.transcriptions.create`), update `transcribe_file` accordingly.
- The LLM call requests JSON-only output; occasionally the model may produce text around the JSON — the backend tries to extract and parse the JSON block.
- For production: add authentication, persistent storage for uploads, rate-limiting, retry/backoff for API calls, and speaker diarization pipeline if needed.

## Deliverables
- This folder contains a working demo and a simple frontend. Use it as a starting point for enhancements such as diarization, calendar integration, or Slack notifications.

## License
MIT
