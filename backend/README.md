# Backend setup

The backend uses PhoWhisper to transcribe Vietnamese audio.

## Install Python requirements

From the repository root, create and activate a virtual environment, then install
the pinned dependencies:

```powershell
Set-Location backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On macOS or Linux, activate the environment with:

```bash
source .venv/bin/activate
```

## Install ffmpeg

`ffmpeg` is required for reading and resampling audio files.

On Windows, install it with WinGet:

```powershell
winget install Gyan.FFmpeg.Shared
```

On macOS:

```bash
brew install ffmpeg
```

On Debian or Ubuntu:

```bash
sudo apt update
sudo apt install ffmpeg
```

Verify the installation:

```text
ffmpeg -version
```

## Run the API

From the repository root:

```powershell
Set-Location backend
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

The API exposes `POST /sessions`, `POST /attempts`, `GET /attempts/{attempt_id}`,
and `GET /audio/{prompt_id}` for the matching reference recording in `Audio/`.
It accepts browser WebM/MP4 or WAV uploads, converts them to 16 kHz mono WAV with
FFmpeg, transcribes with PhoWhisper, compares measurable tone contours against
the matching prompt recording in `Audio/`, and asks the configured Anthropic
model to explain the combined transcript and acoustic evidence.

Set `ANTHROPIC_API_KEY` in `backend/.env` (or in the backend process environment)
before running attempts. For acoustic tone comparison, the backend selects the
native clip from `Audio/` using the submitted `prompt_id` and converts it to WAV
before extracting contours. Syllables without enough voiced pitch data are not
scored acoustically; other detected differences remain transcript-based.
