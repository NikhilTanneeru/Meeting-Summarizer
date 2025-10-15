
import os
import tempfile
import logging
from pathlib import Path
from dotenv import load_dotenv
from flask import Flask, request, jsonify, send_from_directory, abort

import json
import re
from google import genai
from faster_whisper import WhisperModel

# ----------------------
# Load environment
# ----------------------
load_dotenv()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env")

# Initialize Gemini
client = genai.Client(api_key=GEMINI_API_KEY)

# Initialize Whisper model globally
whisper_model = WhisperModel("small",  device="cpu")  

# ----------------------
# Logging
# ----------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("meeting-summarizer")

# ----------------------
# Flask app
# ----------------------
app = Flask(__name__, static_folder="../frontend", static_url_path="")

# ----------------------
# Transcription function using Whisper (local)
# ----------------------
def transcribe_file(file_path: str) -> str:
    try:
        logger.info("Transcribing audio locally...")
        segments, info = whisper_model.transcribe(file_path)
        transcript_text = " ".join([segment.text.strip() for segment in segments])
        return transcript_text
    except Exception as e:
        logger.exception("Transcription failed")
        raise RuntimeError("Transcription failed") from e

# ----------------------
# Summarization function using Gemini
# ----------------------
def summarize_transcript(transcript_text: str) -> dict:
    system_prompt = (
        "You are a concise, action-oriented meeting assistant. "
        "Given a meeting transcript, produce a JSON object with keys: summary, decisions, action_items. "
        "summary: short paragraph (2-4 sentences) summarizing the meeting. "
        "decisions: array of short strings describing decisions made. "
        "action_items: array of objects with keys: task (string), assignee (string or null), due_date (string or null), notes (string or null). "
        "Return ONLY valid JSON. If information is missing, use null for that value."
    )
    user_prompt = f"Transcript:\n\n{transcript_text}\n\nRespond with JSON only as described."

    try:
        response_stream = client.models.generate_content_stream(
            model="gemini-2.0-flash",
            contents=f"{system_prompt}\n\n{user_prompt}"
        )
        content = ""
        for chunk in response_stream:
            if hasattr(chunk, "text") and chunk.text:
                content += chunk.text
    except Exception as e:
        logger.exception("LLM summarization failed")
        raise RuntimeError("Summarization failed") from e

    try:
        m = re.search(r"(\{[\s\S]*\})", content)
        json_text = m.group(1) if m else content
        parsed = json.loads(json_text)
        return parsed
    except Exception:
        logger.warning("Failed to parse JSON; returning free-text fallback")
        return {"summary": content, "decisions": [], "action_items": []}

# ----------------------
# API endpoint: Upload + Summarize
# ----------------------
@app.route("/api/upload", methods=["POST"])
def upload_audio():
    if "file" not in request.files:
        return abort(400, description="No file uploaded")
    
    file = request.files["file"]
    if file.filename == "":
        return abort(400, description="No selected file")

    suffix = Path(file.filename).suffix or ".wav"
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            file.save(tmp.name)
            tmp_path = tmp.name

        logger.info(f"Saved uploaded file to {tmp_path}")
        transcript = transcribe_file(tmp_path)
        if not transcript:
            return abort(500, description="Transcription returned empty text")

        summary_json = summarize_transcript(transcript)
        result = {
            "transcript": transcript,
            "summary": summary_json.get("summary"),
            "decisions": summary_json.get("decisions", []),
            "action_items": summary_json.get("action_items", []),
        }
        return jsonify(result)
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass

# ----------------------
# API endpoint: Health check
# ----------------------
@app.route("/api/health")
def health():
    return jsonify({"status": "ok"})

# ----------------------
# Serve frontend
# ----------------------
@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path):
    if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, "index.html")

# ----------------------
# Run Flask
# ----------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
