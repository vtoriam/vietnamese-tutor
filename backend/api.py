import subprocess
import tempfile
import uuid
import wave
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

MAX_AUDIO_BYTES = 10 * 1024 * 1024
MIN_DURATION_SECONDS = 0.5
MAX_DURATION_SECONDS = 5.0
AUDIO_DIRECTORY = Path(__file__).parent / "Audio"
AUDIO_FILES = {
    "pilot_001": "xinchao.m4a",
    "pilot_002": "bankhoekhong.m4a",
    "pilot_004": "xinloi.m4a",
    "pilot_010": "Oigioioi.m4a",
    "pilot_011": "dungroi.m4a",
}

app = FastAPI(title="Vietnamese Pronunciation Tutor API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_origin_regex=r"https://.*\.trycloudflare\.com",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sessions = {}
attempts = {}
attempts_lock = Lock()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def error_attempt(attempt_id, code, message):
    with attempts_lock:
        attempt = attempts[attempt_id]
        attempt["status"] = "failed"
        attempt["error"] = {"code": code, "message": message}


def wav_duration_seconds(path):
    with wave.open(str(path), "rb") as wav_file:
        return wav_file.getnframes() / float(wav_file.getframerate())


def convert_to_wav(source_path, wav_path):
    command = [
        "ffmpeg", "-y", "-i", str(source_path),
        "-vn", "-ac", "1", "-ar", "16000",
        str(wav_path),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "FFmpeg could not convert the audio")


def process_attempt(attempt_id, source_path, target_text, prompt_id):
    wav_path = None
    reference_wav_path = None
    try:
        from transcribe import analyse
        from compare import compare_audio_reference
        from feedback import combine_differences, get_feedback
        import tone_features as tf

        with attempts_lock:
            attempts[attempt_id]["status"] = "transcribing"

        wav_path = Path(source_path).with_name("normalized.wav")
        convert_to_wav(source_path, wav_path)

        duration = wav_duration_seconds(wav_path)
        if duration < MIN_DURATION_SECONDS:
            error_attempt(attempt_id, "AUDIO_TOO_SHORT", "The recording was too short.")
            return
        if duration > MAX_DURATION_SECONDS:
            error_attempt(attempt_id, "AUDIO_TOO_LONG", "The recording was longer than 5 seconds.")
            return

        asr = analyse(str(wav_path))
        transcript = asr["text"].strip()
        with attempts_lock:
            attempts[attempt_id]["transcript"] = transcript or None

        if not transcript:
            error_attempt(attempt_id, "NO_SPEECH_DETECTED", "No speech could be detected.")
            return

        with attempts_lock:
            attempts[attempt_id]["status"] = "analysing"

        confidence = {
            "mean": asr["mean_confidence"],
            "min": asr["min_confidence"],
        }
        words = tf.syllables_from_text(target_text)
        learner_f0_avg = tf.utterance_f0_avg(str(wav_path), len(words))
        acoustic_result = None
        if learner_f0_avg is not None:
            reference_path = AUDIO_DIRECTORY / AUDIO_FILES[prompt_id]
            reference_wav_path = Path(source_path).with_name("reference.wav")
            convert_to_wav(reference_path, reference_wav_path)
            acoustic_result = compare_audio_reference(
                str(wav_path),
                target_text,
                learner_f0_avg,
                str(reference_wav_path),
            )

        differences = combine_differences(target_text, transcript, acoustic_result)
        llm_result = get_feedback(
            target_text,
            "",
            transcript,
            confidence,
            detected_differences=differences,
        )
        feedback = llm_result["feedback"]
        acoustic_tone_indices = {
            item["word_index"]
            for item in (acoustic_result or {}).get("detected_differences", [])
        }
        for item in feedback["items"]:
            item["estimated_from_transcript"] = not (
                item["category"] == "tone"
                and item["word_index"] in acoustic_tone_indices
            )
        feedback["acoustic"] = None
        with attempts_lock:
            attempts[attempt_id]["status"] = "done"
            attempts[attempt_id]["feedback"] = feedback
    except Exception as exc:
        error_attempt(
            attempt_id,
            "ANALYSIS_FAILED",
            f"Could not analyse the recording: {exc}",
        )
    finally:
        for path in (source_path, wav_path, reference_wav_path):
            if path:
                try:
                    Path(path).unlink(missing_ok=True)
                except OSError:
                    pass
        try:
            Path(source_path).parent.rmdir()
        except OSError:
            pass


@app.post("/sessions", status_code=201)
async def create_session():
    session_id = f"sess_{uuid.uuid4().hex[:8]}"
    session = {"session_id": session_id, "created_at": utc_now()}
    sessions[session_id] = session
    return session


@app.get("/audio/{prompt_id}")
async def get_prompt_audio(prompt_id: str):
    filename = AUDIO_FILES.get(prompt_id)
    if filename is None:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Audio not found"})

    audio_path = AUDIO_DIRECTORY / filename
    if not audio_path.is_file():
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Audio file not found"})

    return FileResponse(audio_path, media_type="audio/mp4")


@app.post("/attempts", status_code=202)
async def create_attempt(
    background_tasks: BackgroundTasks,
    session_id: str = Form(...),
    prompt_id: str = Form(...),
    target_text: str = Form(...),
    unit: str = Form(...),
    dialect: str = Form("north"),
    feedback_language: str = Form("en"),
    audio: UploadFile = File(...),
):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Unknown session_id"})
    if prompt_id not in AUDIO_FILES:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Unknown prompt_id"})
    if unit not in {"word", "phrase", "sentence"}:
        raise HTTPException(status_code=400, detail={"code": "INVALID_REQUEST", "message": "Invalid unit"})
    if dialect != "north" or feedback_language != "en":
        raise HTTPException(status_code=400, detail={"code": "INVALID_REQUEST", "message": "Invalid dialect or feedback language"})

    audio_bytes = await audio.read(MAX_AUDIO_BYTES + 1)
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail={"code": "AUDIO_TOO_LARGE", "message": "Audio file is too large"})

    if not audio_bytes:
        raise HTTPException(status_code=400, detail={"code": "INVALID_REQUEST", "message": "Audio file is empty"})

    attempt_id = f"att_{uuid.uuid4().hex[:8]}"
    attempt = {
        "attempt_id": attempt_id,
        "session_id": session_id,
        "prompt_id": prompt_id,
        "status": "uploading",
        "created_at": utc_now(),
        "transcript": None,
        "feedback": None,
        "error": None,
    }
    with attempts_lock:
        attempts[attempt_id] = attempt

    suffix = Path(audio.filename or "recording").suffix.lower() or ".wav"
    if suffix not in {".wav", ".webm", ".mp3", ".m4a", ".ogg", ".flac", ".mp4"}:
        raise HTTPException(status_code=415, detail={"code": "UNSUPPORTED_AUDIO", "message": "Unsupported audio format"})

    temporary_directory = tempfile.mkdtemp(prefix="vietnamese-tutor-")
    source_path = str(Path(temporary_directory) / f"input{suffix}")
    Path(source_path).write_bytes(audio_bytes)

    background_tasks.add_task(process_attempt, attempt_id, source_path, target_text, prompt_id)
    return {"attempt_id": attempt_id, "status": "uploading"}


@app.get("/attempts/{attempt_id}")
async def get_attempt(attempt_id: str):
    with attempts_lock:
        attempt = attempts.get(attempt_id)
        if attempt is None:
            raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Attempt not found"})
        return dict(attempt)
