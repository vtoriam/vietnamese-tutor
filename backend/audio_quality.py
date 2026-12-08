"""
Recording quality check, run before any analysis.

Bad audio gives bad tone verdicts: a clipped or very quiet recording bends the pitch track, and
background noise hides the quiet endings where hỏi, ngã and nặng show. Rather than judge such a
recording, the app asks the learner to record again. The limits are deliberately lenient (every one
of the native reference clips passes, including the noisy takes left out of the reference) so a
normal laptop microphone in a quiet room is never rejected.

    from audio_quality import check
    problem = check("normalized.wav")   # None, or {"code", "message", "measures"}
"""
import wave

import numpy as np

FRAME_S = 0.02             # 20 ms frames
QUIET_DBFS = -42.0         # loudest 20 ms of the recording below this = too quiet
CLIP_LEVEL = 0.99          # a sample at 99 % of full scale or more counts as clipped...
CLIP_FRACTION = 0.01       # ...and more than 1 % of samples clipped = distorted
MIN_SNR_DB = 10.0          # speech (loud frames) vs background (quiet frames); below = too noisy


def _read(path):
    with wave.open(str(path), "rb") as w:
        sr, width, n = w.getframerate(), w.getsampwidth(), w.getnframes()
        raw = w.readframes(n)
    if width != 2:
        raise ValueError("expected 16-bit audio")
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0, sr


def measure(path):
    """Loudness (dBFS of the loudest frame), clipped fraction and signal-to-noise ratio (dB)."""
    y, sr = _read(path)
    hop = int(FRAME_S * sr)
    if len(y) < 2 * hop:
        return {"peak_dbfs": -120.0, "clipped_fraction": 0.0, "snr_db": 0.0}
    frames = y[: len(y) // hop * hop].reshape(-1, hop)
    rms_db = 20 * np.log10(np.sqrt(np.mean(frames ** 2, axis=1)) + 1e-9)
    return {
        "peak_dbfs": round(float(rms_db.max()), 1),
        "clipped_fraction": round(float(np.mean(np.abs(y) >= CLIP_LEVEL)), 4),
        # loud frames (speech) vs quiet frames (background between and around the words)
        "snr_db": round(float(np.percentile(rms_db, 95) - np.percentile(rms_db, 10)), 1),
    }


def check(path):
    """None if the recording is fine to analyse, else the problem and what to do about it."""
    m = measure(path)
    if m["peak_dbfs"] < QUIET_DBFS:
        return {"code": "AUDIO_TOO_QUIET", "measures": m,
                "message": "The recording was very quiet. Move closer to the microphone and speak up a little."}
    if m["clipped_fraction"] > CLIP_FRACTION:
        return {"code": "AUDIO_CLIPPED", "measures": m,
                "message": "The recording was too loud and got distorted. Move a little further from the microphone."}
    if m["snr_db"] < MIN_SNR_DB:
        return {"code": "AUDIO_TOO_NOISY", "measures": m,
                "message": "There was too much background noise to hear your tones. Try somewhere quieter."}
    return None
