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

# Pitch range: how far the voice moves across the six tones, as the 10th-90th percentile span of
# all voiced frames in semitones re the speaker's average. Learners often move their pitch much
# less than native speakers, so their contours are stretched by NATIVE_RANGE_ST / learner range
# before comparing; then a correct shape said with a narrow range is not marked as wrong.
NATIVE_RANGE_ST = 6.4        # native speaker's ma set: 7.0, 6.6 and 5.6 st over rounds 1-3
RANGE_SCALE_LIMITS = (0.7, 1.6)   # don't over-stretch a nearly flat or noisy calibration



class CalibrationError(ValueError):
    """Not enough usable recordings to calibrate."""


def _recording_f0(path):
    """(voiced F0 frames in Hz, None) for one recording, or (None, reason it can't be used)."""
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
    return (voiced, round(len(seg) / tf.SR * 1000)), None


def calibrate(paths, words=CALIB_WORDS):
    """Average F0 from the calibration recordings. Raises CalibrationError if too few are usable."""
    means, frames, rejected = [], [], []
    ngang_ms = None
    for word, path in zip(words, paths):
        got, reason = _recording_f0(path)
        if got is None:
            rejected.append({"word": word, "reason": reason})
        else:
            voiced, duration_ms = got
            if word == words[0]:
                ngang_ms = duration_ms            # "ma": the learner's own level-tone length
            means.append(float(np.mean(voiced)))
            frames.append(voiced)
    if len(means) < MIN_USABLE:
        raise CalibrationError(
            f"Only {len(means)} of {len(paths)} recordings were usable (need {MIN_USABLE}). "
            + "; ".join(f"{r['word']}: {r['reason']}" for r in rejected))
    f0_avg = float(np.mean(means))
    semitones = 12 * np.log2(np.concatenate(frames) / f0_avg)
    range_st = float(np.percentile(semitones, 90) - np.percentile(semitones, 10))
    scale = float(np.clip(NATIVE_RANGE_ST / max(range_st, 0.1), *RANGE_SCALE_LIMITS))
    return {"f0_avg_hz": round(f0_avg, 1), "used": len(means), "rejected": rejected,
            "range_st": round(range_st, 2), "range_scale": round(scale, 2), "ngang_ms": ngang_ms}


if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    try:
        print(json.dumps(calibrate(sys.argv[1:]), ensure_ascii=False, indent=2))
    except CalibrationError as e:
        sys.exit(f"Calibration failed: {e}")
