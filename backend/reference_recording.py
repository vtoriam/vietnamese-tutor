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
import base64
import binascii
import csv
import json
import os
import re
import shutil
import subprocess
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

import speaker_options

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
    _check_speaker(speaker)
    if not ROUND_ID.match(round_id):
        raise _error(400, "INVALID_REQUEST", "Round must look like round1 (round1 to round9).")


def _phrases():
    with open(PHRASES_CSV, encoding="utf-8", newline="") as f:
        return [{"num": int(r["num"]), "text": r["text"], "syllables": int(r["syllables"])}
                for r in csv.DictReader(f)]


def _clip_path(speaker, round_id, num):
    return RECORDINGS_DIR / speaker / round_id / f"{num:03d}.wav"


class Registration(BaseModel):
    """The form a reference speaker fills in and signs before recording."""
    name_vi: str                       # full name, as written in Vietnamese
    date_of_birth: date
    gender: str
    country: str                       # a code from speaker_options.COUNTRIES
    country_other: str | None = None   # in words, when country == "other"
    home_city: str
    home_province: str                 # from speaker_options (or "outside Vietnam")
    dialect: str
    consent_version: str               # must match the consent text the form showed
    consent_agreed: bool
    signature_png: str                 # data:image/png;base64,... drawn with the mouse or finger


def _check_speaker(speaker):
    if not ENABLED:
        raise _error(403, "RECORDING_DISABLED",
                     "Reference recording is off. Start the API with ENABLE_REFERENCE_RECORDING=1.")
    if not SPEAKER_ID.match(speaker):
        raise _error(400, "INVALID_REQUEST",
                     "Speaker id: lowercase letters, digits, - or _ (up to 32, no spaces).")


def _registration_problem(r: Registration, today: date):
    """The first thing wrong with the form, in words, or None."""
    if not r.consent_agreed:
        return "The speaker must agree to the consent text."
    if r.consent_version != speaker_options.CONSENT_VERSION:
        return "The consent text has changed. Reload the page and ask the speaker to read it again."
    if not (1 <= len(r.name_vi.strip()) <= 100) or not any(c.isalpha() for c in r.name_vi):
        return "Enter the speaker's full name (up to 100 letters)."
    if not (1 <= len(r.home_city.strip()) <= 100):
        return "Enter the home city (up to 100 letters)."
    born = r.date_of_birth
    age = today.year - born.year - ((today.month, today.day) < (born.month, born.day))
    if born.year < 1900 or age < 0:
        return "Check the date of birth."
    if age < 18:
        return "Speakers must be 18 or older."
    if r.gender not in {g["value"] for g in speaker_options.GENDERS}:
        return "Choose a gender from the list."
    if r.country not in {c["value"] for c in speaker_options.COUNTRIES}:
        return "Choose a country from the list."
    if r.country == "other" and not (r.country_other or "").strip():
        return "Write the country of residence."
    if r.home_province not in speaker_options.ALL_PROVINCES:
        return "Choose a home province from the list."
    if r.dialect not in {d["value"] for d in speaker_options.DIALECTS}:
        return "Choose a dialect from the list."
    return None


def _decode_signature(data_url):
    """The PNG bytes of the signature, or None if it isn't a reasonable PNG."""
    prefix = "data:image/png;base64,"
    if not data_url.startswith(prefix):
        return None
    try:
        png = base64.b64decode(data_url[len(prefix):], validate=True)
    except (binascii.Error, ValueError):
        return None
    return png if png.startswith(b"\x89PNG\r\n\x1a\n") and len(png) <= 500_000 else None


@router.get("/options")
def form_options():
    """The choices and consent text for the registration form."""
    if not ENABLED:
        raise _error(403, "RECORDING_DISABLED",
                     "Reference recording is off. Start the API with ENABLE_REFERENCE_RECORDING=1.")
    return speaker_options.as_json()


@router.get("/{speaker}")
def registration_status(speaker: str):
    """Has this speaker already signed the form?"""
    _check_speaker(speaker)
    return {"registered": (RECORDINGS_DIR / speaker / "registration.json").is_file()}


@router.post("/{speaker}/registration", status_code=201)
def register(speaker: str, registration: Registration):
    """Save the signed form. A signed form is never overwritten."""
    _check_speaker(speaker)
    problem = _registration_problem(registration, date.today())
    if problem:
        raise _error(400, "INVALID_REQUEST", problem)
    png = _decode_signature(registration.signature_png)
    if png is None:
        raise _error(400, "INVALID_REQUEST", "Draw the signature in the box.")
    folder = RECORDINGS_DIR / speaker
    if (folder / "registration.json").is_file():
        raise _error(409, "ALREADY_REGISTERED", f"Speaker '{speaker}' has already signed. Use a new speaker id.")

    folder.mkdir(parents=True, exist_ok=True)
    (folder / "signature.png").write_bytes(png)
    record = registration.model_dump(mode="json", exclude={"signature_png"})
    record.update(speaker=speaker, signature_file="signature.png",
                  signed_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    (folder / "registration.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"registered": True}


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
