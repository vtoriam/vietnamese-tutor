"""
Learner calibration: the speaker's average pitch (F0), used to put their tone
contours on the same semitone scale as the native reference.

The learner reads the six tones on one syllable: ma, má, mà, mả, mã, mạ.
F0 average = mean of the per-recording mean F0 (Eq 12-13), the same formula
used for the native speaker (tone_features.speaker_f0_avg). The six covers all
tones once, so rising and falling tones balance out; on the native speaker this
set gives 249.6 Hz vs 250.2 Hz from all 18 minimal-set words (0.04 semitones).

Usage:
    python3 calibration.py ma.wav má.wav mà.wav mả.wav mã.wav mạ.wav
From other code:
    from calibration import calibrate, CalibrationError
    result = calibrate([path1, ..., path6])     # {"f0_avg_hz": ..., "used": ..., "rejected": [...]}
"""
import json
import sys

import numpy as np

import tone_features as tf

CALIB_WORDS = ["ma", "má", "mà", "mả", "mã", "mạ"]
MIN_USABLE = 4            # need at least this many of the 6 recordings to be usable
MIN_VOICED_FRAMES = 10    # 100 ms of pitch in a recording
F0_RANGE_HZ = (60, 400)   # plausible adult speaking pitch


class CalibrationError(ValueError):
    """Not enough usable recordings to calibrate."""


def _recording_f0(path):
    """(mean F0 in Hz, None) for one recording, or (None, reason it can't be used)."""
    try:
        seg = tf.segment(tf.load(str(path)))[0]
    except ValueError:
        return None, "no speech found"
    f0 = tf.pitch(seg)[0]
    voiced = f0[~np.isnan(f0)]
    if voiced.size < MIN_VOICED_FRAMES:
        return None, "too little voiced sound (whispered or too short?)"
    mean = float(np.mean(voiced))
    if not F0_RANGE_HZ[0] <= mean <= F0_RANGE_HZ[1]:
        return None, f"pitch {mean:.0f} Hz outside the expected range"
    return mean, None


def calibrate(paths, words=CALIB_WORDS):
    """Average F0 from the calibration recordings. Raises CalibrationError if too few are usable."""
    means, rejected = [], []
    for word, path in zip(words, paths):
        f0, reason = _recording_f0(path)
        if f0 is None:
            rejected.append({"word": word, "reason": reason})
        else:
            means.append(f0)
    if len(means) < MIN_USABLE:
        raise CalibrationError(
            f"Only {len(means)} of {len(paths)} recordings were usable (need {MIN_USABLE}). "
            + "; ".join(f"{r['word']}: {r['reason']}" for r in rejected))
    return {"f0_avg_hz": round(float(np.mean(means)), 1), "used": len(means), "rejected": rejected}


if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    try:
        print(json.dumps(calibrate(sys.argv[1:]), ensure_ascii=False, indent=2))
    except CalibrationError as e:
        sys.exit(f"Calibration failed: {e}")
