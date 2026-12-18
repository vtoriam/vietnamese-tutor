"""
Developer-only: record native reference speakers in the browser.

This is the first feature that SAVES audio, so it is off unless you start the API with
ENABLE_REFERENCE_RECORDING=1, and the front-end page is only reachable with ?dev&record_reference.
Only record a speaker who has signed the consent form (the page asks you to confirm this).

Clips are saved OUTSIDE the repo (participant audio is never committed), in the same layout that
split_100.m produces, one folder per speaker:

  <REFERENCE_RECORDINGS_DIR>/<speaker>/round<N>/001..100.wav     (default: vietnam/reference-recordings)
  <REFERENCE_RECORDINGS_DIR>/<speaker>/meta.json                 who/when and that consent was confirmed

so build_reference.py works unchanged:

  python3 build_reference.py --clips ../../reference-recordings/<speaker> --out <folder>
"""
import csv
import json
import os
import re
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

ENABLED = os.getenv("ENABLE_REFERENCE_RECORDING") == "1"
_ROOT = Path(__file__).resolve().parent.parent.parent
PHRASES_CSV = Path(os.getenv("PHRASES_CSV", _ROOT / "phrases.csv"))
RECORDINGS_DIR = Path(os.getenv("REFERENCE_RECORDINGS_DIR", _ROOT / "reference-recordings"))

SPEAKER_ID = re.compile(r"^[a-z0-9][a-z0-9_-]{0,31}$")    # becomes a folder name, so keep it plain
ROUND_ID = re.compile(r"^round[1-9]$")

router = APIRouter(prefix="/reference-recording")


def _error(status, code, message):
    return HTTPException(status_code=status, detail={"code": code, "message": message})


def _check(speaker, round_id):
    if not ENABLED:
        raise _error(403, "RECORDING_DISABLED",
                     "Reference recording is off. Start the API with ENABLE_REFERENCE_RECORDING=1.")
    if not SPEAKER_ID.match(speaker):
        raise _error(400, "INVALID_REQUEST",
                     "Speaker id: lowercase letters, digits, - or _ (up to 32, no spaces).")
    if not ROUND_ID.match(round_id):
        raise _error(400, "INVALID_REQUEST", "Round must look like round1 (round1 to round9).")


def _phrases():
    with open(PHRASES_CSV, encoding="utf-8", newline="") as f:
        return [{"num": int(r["num"]), "text": r["text"], "syllables": int(r["syllables"])}
                for r in csv.DictReader(f)]


def _clip_path(speaker, round_id, num):
    return RECORDINGS_DIR / speaker / round_id / f"{num:03d}.wav"


@router.get("/{speaker}/{round_id}")
def list_phrases(speaker: str, round_id: str):
    """All phrases, with which ones this speaker has already recorded in this round."""
    _check(speaker, round_id)
    return {"phrases": [{**p, "recorded": _clip_path(speaker, round_id, p["num"]).is_file()}
                        for p in _phrases()]}


@router.post("/{speaker}/{round_id}/{num}", status_code=201)
def save_clip(speaker: str, round_id: str, num: int,
              consent_confirmed: bool = Form(...), audio: UploadFile = File(...)):
    """Save one phrase (a redo overwrites the earlier take)."""
    _check(speaker, round_id)
    if not consent_confirmed:
        raise _error(400, "CONSENT_REQUIRED", "Confirm that the speaker has signed the consent form.")
    if num not in {p["num"] for p in _phrases()}:
        raise _error(404, "NOT_FOUND", f"No phrase {num} in phrases.csv")

    target = _clip_path(speaker, round_id, num)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "upload"
        source.write_bytes(audio.file.read())
        converted = Path(tmp) / "clip.wav"
        # mono 48 kHz 16-bit: the browser records 48 kHz, the same rate as the split_100.m clips
        result = subprocess.run(
            ["ffmpeg", "-y", "-i", str(source), "-vn", "-ac", "1", "-ar", "48000",
             "-c:a", "pcm_s16le", str(converted)], capture_output=True, text=True)
        if result.returncode != 0:
            raise _error(400, "UNREADABLE_AUDIO", "FFmpeg could not read that recording.")
        shutil.move(str(converted), target)

    meta = RECORDINGS_DIR / speaker / "meta.json"
    if not meta.is_file():
        meta.write_text(json.dumps({
            "speaker": speaker, "consent_confirmed": True,
            "first_saved": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=2))
    return {"num": num, "round": round_id, "saved": True}
