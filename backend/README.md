# Backend setup

The backend transcribes Vietnamese audio with PhoWhisper, checks tones with pitch analysis (DSP) against a
native reference, and uses an LLM to explain the result. See the main README for an overview.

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

Set `ANTHROPIC_API_KEY` in `backend/.env` (or in the backend process environment) first. Optionally
run `python3 download_aligner.py` once to download the forced-aligner model; without it, phrases are
cut into syllables by dips in loudness instead.

**Endpoints:** `POST /sessions`, `POST /sessions/{session_id}/calibration` (the voice check),
`POST /attempts`, `GET /attempts/{attempt_id}`, `GET /audio/{prompt_id}` (native recordings, off by
default, see `NATIVE_AUDIO_PLAYBACK` below) and `POST /survey`. The full contract is in
`../contract/openapi.yaml`.

**What happens to a recording:** the upload (browser WebM/MP4 or WAV) is converted to 16 kHz mono WAV
with FFmpeg and checked for quality (too quiet, clipped or noisy recordings are rejected). Then two
phases run in parallel:

- **Transcription:** PhoWhisper transcribes the recording, and `feedback.py` aligns it with the target
  word by word and classifies each difference (tone, vowel, initial or final consonant). Skipped for
  single-syllable tone drills.
- **Pitch (DSP):** `tone_features.py` cuts the recording into syllables (forced aligner or energy dips)
  and tracks pitch with pYIN; `compare.py` compares each syllable's contour with the native reference
  in `reference_align/` (or `reference/`) for `native_*` prompts, or with the matching recording in
  `Audio/` for the team's `pilot_*` prompts. Each syllable is labelled right, wrong or unclear.

Both results go to the configured Anthropic model, which explains them in plain English; it does not
decide what is wrong. If nothing is wrong, or the LLM call fails, plain code writes the feedback.
Recordings are deleted after analysis.

## Settings, speed and rebuilding the reference

Set these when starting the API, e.g. `LLM_MODEL=claude-haiku-5-5 uvicorn api:app --port 8000`.

| Setting | Default | What it does |
|---|---|---|
| `LLM_MODEL` | `claude-sonnet-5-5` | Model that writes phrase feedback (`claude-haiku-5-5` is fastest). Single-word tone drills don't use the LLM. |
| `SEGMENTER` | `auto` | How phrases are cut into syllables. `auto` uses the forced aligner only if its model is downloaded (`python3 download_aligner.py`) **and** `reference_align/` was built with the same method; otherwise energy dips. `align` forces it, `energy` never uses it. The reference builders ignore this: the output folder decides (`reference_align/` = aligner, `reference/` = energy dips). With the aligner, tones are measured from just before the vowel when the syllable starts with a voiced consonant (b, đ, l, m, n...), so the consonant's own pitch isn't judged as tone. |
| `ASR_DEVICE` | `auto` | Where PhoWhisper runs: NVIDIA GPU, else the Mac GPU (Apple Silicon), else CPU. If the GPU fails it switches to the CPU by itself. `cpu` forces the CPU. The backend prints which one it uses at start-up and in each attempt's timings. |
| `NATIVE_AUDIO_PLAYBACK` | off | Lets learners hear the native reference speaker's recordings. **Leave off** unless that speaker has agreed in writing: their consent covers analysis and listening by the research team only. The pitch check works without it. |
| `SAVE_DEBUG_AUDIO` | off | Developer testing only: keeps a copy of each recording in `vietnam/debug-audio/`. Never on for participants. |

**Speed.** The pitch check runs alongside PhoWhisper instead of after it; pitch tracking uses a 0.25-semitone grid
(~4x faster, contours change by ~0.07 st on average); the LLM isn't called when there is nothing to explain; and if the
LLM call fails, the same evidence is turned into feedback by plain code (`feedback_source` in each attempt records which).
Each attempt prints its timings (transcribe / pitch / feedback / total) in the backend terminal.

**Recording quality and versions.** Recordings that are too quiet, distorted (clipped) or noisy are
rejected with a "record again" message before any analysis (`audio_quality.py`; all native clips pass).
The browser records the raw microphone signal (no noise suppression or automatic volume). Every attempt
carries a `pipeline` stamp (code commit, reference and build date, segmenter, settings), also printed at
start-up, so study results from different versions can be told apart. Nothing is written to disk.

**Rebuild the reference after changing how audio is cut or pitch-tracked** (both take a few minutes):

```bash
source .venv/bin/activate          # the aligner needs the venv's torch/transformers
python3 build_reference.py && python3 compile_reference.py                       # energy reference/
python3 build_reference.py --out reference_align && \
python3 compile_reference.py --ref reference_align                                # aligned reference_align/
python3 loo_eval.py reference_align   # native false-flag rate (leave-one-out), to compare settings
```

