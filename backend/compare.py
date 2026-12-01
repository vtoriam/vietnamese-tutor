"""
Compare a learner's attempt with the native reference (reference_final.json).

Plain arithmetic, no interpretation: for each syllable the learner's 10-point
contour is shifted to the native average level (so only the shape counts) and
each point is checked against the native mean +/- tolerance. Points outside the
band are reported by position (start / middle / end), direction and size. The
LLM gets both contours plus that one line and does the explaining.

Usage:
    python3 compare.py calib1.wav ... calib6.wav --target attempt.wav --text "xin chào"
    python3 compare.py --f0 132.4 --target attempt.wav --text "xin chào"

From other code:
    from compare import compare, load_reference
    result = compare("attempt.wav", "xin chào", learner_f0_avg, load_reference())
    result["detected_differences"]   # -> merge into feedback.py's list
"""
import argparse
import json
import unicodedata
from pathlib import Path

import numpy as np

import tone_features as tf

HERE = Path(__file__).resolve().parent
REFERENCE = HERE / "reference" / "reference_final.json"

MIN_POINTS = 5            # need pitch at >= this many of the 10 points to judge a syllable
DURATION_MARGIN = 0.3     # learners are slower: flag only outside native range +/- 30 %
REGIONS = [(0, 3, "start"), (3, 7, "middle"), (7, 10, "end")]    # point index ranges


def _key(text):
    """Phrase key: syllables, lower case, no punctuation, NFC."""
    return " ".join(unicodedata.normalize("NFC", w) for w in tf.syllables_from_text(text))


def load_reference(path=REFERENCE):
    """{phrase key: phrase entry} from reference_final.json."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {_key(p["text"]): p for p in data["phrases"]}


def _region(points):
    """Name the part of the syllable that a run of point indices covers."""
    names = [n for a, b, n in REGIONS if any(a <= i < b for i in points)]
    return names[0] if len(names) == 1 else "-".join([names[0], names[-1]])


def _compare_contour(learner, native, tol):
    """Shift learner to the native average, then check each point.
    Returns (shifted learner contour, list of outside runs) or (None, None)."""
    L = np.array([np.nan if v is None else v for v in learner], dtype=float)
    N = np.array([np.nan if v is None else v for v in native], dtype=float)
    T = np.array([np.nan if v is None else v for v in tol], dtype=float)
    ok = ~np.isnan(L) & ~np.isnan(N) & ~np.isnan(T)
    if ok.sum() < MIN_POINTS:
        return None, None
    shifted = L + (N[ok].mean() - L[ok].mean())          # remove overall height difference
    diff = shifted - N
    outside = [i for i in range(len(diff)) if ok[i] and abs(diff[i]) > T[i]]

    runs, cur = [], []                                   # group neighbouring points
    for i in outside:
        if cur and (i != cur[-1] + 1 or np.sign(diff[i]) != np.sign(diff[cur[-1]])):
            runs.append(cur)
            cur = []
        cur.append(i)
    if cur:
        runs.append(cur)
    summary = [{
        "points": f"{r[0] + 1}-{r[-1] + 1}" if len(r) > 1 else str(r[0] + 1),
        "part": _region(r),
        "direction": "too high" if diff[r[0]] > 0 else "too low",
        "max_semitones": round(float(np.max(np.abs(diff[r]))), 1),
    } for r in runs]
    return shifted, summary


def _r(values, nd=1):
    return [None if v is None or np.isnan(v) else round(float(v), nd) for v in values]


def compare(attempt_path, target_text, learner_f0_avg, reference):
    """Compare one recording with the reference for target_text."""
    words = tf.syllables_from_text(target_text)
    ref = reference.get(_key(target_text))
    result = {"target_text": target_text,
              "reference_phrase": ref["num"] if ref else None,
              "learner_f0_avg_hz": round(float(learner_f0_avg), 1),
              "syllables": [], "detected_differences": []}
    if ref is None:                                   # not in the native set: no acoustic check
        result["note"] = "phrase not in the native reference - transcript-only feedback"
        return result

    learner = tf.extract(str(attempt_path), learner_f0_avg, words=words)
    for i, (word, mine, nat) in enumerate(zip(words, learner, ref["syllables"])):
        shifted, outside = _compare_contour(mine["contour_semitones_10pt"],
                                            nat["contour_mean"], nat["contour_tolerance"])
        lo, hi = nat["duration_ms_range"]
        lo, hi = lo * (1 - DURATION_MARGIN), hi * (1 + DURATION_MARGIN)
        dur_off = not lo <= mine["duration_ms"] <= hi

        if shifted is None:
            verdict = "not measurable"                # whisper / too little pitch: don't blame learner
        elif outside or dur_off:
            verdict = "differs"
        else:
            verdict = "matches native"
        result["syllables"].append({"word_index": i, "syllable": word,
                                    "expected_tone": nat["tone"], "result": verdict})
        if verdict != "differs":
            continue

        evidence = {
            "your_contour": _r(shifted),
            "native_contour": _r(nat["contour_mean"]),
            "native_tolerance": _r(nat["contour_tolerance"]),
            "outside_native_range": [
                f"points {o['points']} ({o['part']}), {o['direction']} by up to {o['max_semitones']} semitones"
                for o in outside] or "none",
            "duration_ms": {"yours": mine["duration_ms"],
                            "native_range": nat["duration_ms_range"],
                            "outside_native_range": dur_off},
            "voicing_break": {"yours": bool(mine["unvoiced_mid_syllable"]),
                              "native_takes": nat["voicing_break"]},
        }
        result["detected_differences"].append({
            "word_index": i, "expected": word, "heard": None, "category": "tone",
            "expected_tone": nat["tone"], "source": "acoustic", "evidence": evidence})
    return result


if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    ap = argparse.ArgumentParser()
    ap.add_argument("calib", nargs="*", help="learner calibration WAVs (e.g. ma má mà mả mã mạ)")
    ap.add_argument("--f0", type=float, help="learner F0 average in Hz (instead of calib files)")
    ap.add_argument("--target", required=True, help="learner recording")
    ap.add_argument("--text", required=True, help="target text, e.g. 'xin chào'")
    ap.add_argument("--reference", default=REFERENCE, help="reference_final.json")
    a = ap.parse_args()
    if a.f0 is None and not a.calib:
        ap.error("give calibration WAVs or --f0")
    f0 = a.f0 if a.f0 is not None else tf.speaker_f0_avg(a.calib)
    print(json.dumps(compare(a.target, a.text, f0, load_reference(a.reference)),
                     ensure_ascii=False, indent=2))
