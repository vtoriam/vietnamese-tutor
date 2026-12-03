"""
Compare a learner's attempt with native prompt audio or reference_final.json.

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

    result = compare_audio_reference(
        "attempt.wav", "xin chào", learner_f0_avg, "prompt_reference.wav"
    )
"""
import argparse
import json
import unicodedata
from pathlib import Path

import numpy as np

import tone_features as tf

HERE = Path(__file__).resolve().parent
# The reference must be cut into syllables the same way as learner recordings (see SEGMENTER):
# reference/ was built with energy dips, reference_align/ with forced alignment.
REFERENCE = Path(__file__).resolve().parent / ("reference_align" if tf.segmenter_in_use() == "align" else "reference") / "reference_final.json"

MIN_POINTS = 5            # need pitch at >= this many of the 10 points to judge a syllable
# Minimum tolerance around the native line. The reference stores max(2 x SD, 1.5 st) from 2-3 takes;
# leave-one-out on the native speaker's own takes showed 1.5 st falsely failed 6 % of native syllables
# (11 % of phrases); 2.0 st gives 4 % (8 %) and still catches every typical learner tone error.
MIN_TOLERANCE_ST = 2.0
DIRECTION_NATIVE_ST = 1.5   # native rises/falls by at least this much (early vowel -> end)...
DIRECTION_LEARNER_ST = 1.0  # ...and the learner goes the other way by at least this much = wrong
MIN_HEARD_POINTS = 6      # a tone is only judged if pitch was heard at 6+ of the 10 points...
MIN_HEARD_POINTS_CREAKY = 4   # ...or 4+ for nặng/hỏi/ngã, which are often creaky; sắc/ngã must have their end heard
DURATION_MARGIN = 0.3     # learners are slower: flag only outside native range +/- 30 %
# Single words only (see compare()): nặng is short compared with the speaker's own level tone (native: about half as long), so judge it
# against the learner's own "ma" from the voice check, not the native speaker's milliseconds.
NANG_MAX_RATIO = 0.8      # nặng longer than 80 % of the learner's own level tone = not cut short
NANG_FALLBACK = 2.0       # no voice check: allow up to 2x the native nặng length
CONTOUR_TOLERANCE_ST = 1.5  # single prompt takes have no variance estimate
REGIONS = [(0, 3, "start"), (3, 7, "middle"), (7, 10, "end")]    # point index ranges
TONE_MARKS = {
    "\u0300": "huyền",
    "\u0301": "sắc",
    "\u0309": "hỏi",
    "\u0303": "ngã",
    "\u0323": "nặng",
}


def _key(text):
    """Phrase key: syllables, lower case, no punctuation, NFC."""
    return " ".join(unicodedata.normalize("NFC", w) for w in tf.syllables_from_text(text))


def _tone(syllable):
    """Return the tone indicated by a syllable's Vietnamese diacritics."""
    for mark in unicodedata.normalize("NFD", syllable.lower()):
        if mark in TONE_MARKS:
            return TONE_MARKS[mark]
    return "ngang"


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
    T = np.maximum(T, MIN_TOLERANCE_ST)
    ok = ~np.isnan(L) & ~np.isnan(N) & ~np.isnan(T)
    if ok.sum() < MIN_POINTS:
        return None, None
    shifted = L + (N[ok].mean() - L[ok].mean())          # remove overall height difference
    # Timing tolerance: try the whole line one step earlier, as is, and one step later, and keep the
    # best fit. A rise that starts a fraction early or late then still matches, but a rise that falls
    # short (or never comes) can't hide, because every point moves together.
    def aligned(k):
        d, t = np.full(len(N), np.nan), np.full(len(N), np.nan)
        for i in range(len(N)):
            j = i + k if i < len(N) - 2 else i     # the end must still reach the native end
            if 0 <= j < len(N) and not np.isnan(N[j]) and not np.isnan(shifted[i]) and not np.isnan(T[j]):
                d[i], t[i] = shifted[i] - N[j], T[j]
        n_out = int(np.nansum(np.abs(d) > t))
        n_used = int(np.sum(~np.isnan(d)))
        return n_out, -n_used, d, t
    fits = [aligned(k) for k in (0, -1, 1)]          # as-is first, so ties keep the plain comparison
    best = min(fits, key=lambda f: (f[0], f[1]))
    if best[1] > -MIN_POINTS:                        # too few overlapping points after shifting
        best = fits[0]
    diff, T = best[2], best[3]
    outside = [i for i in range(len(diff)) if ok[i] and abs(diff[i]) > T[i]]

    runs, cur = [], []                                   # group neighbouring points
    for i in outside:
        if cur and (i != cur[-1] + 1 or np.sign(diff[i]) != np.sign(diff[cur[-1]])):
            runs.append(cur)
            cur = []
        cur.append(i)
    if cur:
        runs.append(cur)
    # A single point just outside the band is usually timing (the rise starting a moment early
    # or late), not a different tone. Count it only if it is far out (2x the tolerance).
    # Edges: the first two points are where a consonant starts (a humming ng/m/n/l carries its own
    # pitch), so a stretch only there is ignored. At the end, a single last point is ignored (the voice
    # sagging as it stops), but two or more points off at the end still count - a rise that falls short
    # is a real error. A single point elsewhere counts only if far out (2x the tolerance): timing.
    last = len(diff) - 1

    def counts(r):
        if max(r) <= 1:                          # only the consonant onset
            return False
        if r == [last]:                          # only the final sag
            return False
        return len(r) >= 2 or abs(diff[r[0]]) > 2 * T[r[0]]

    runs = [r for r in runs if counts(r)]

    # Direction: staying near the native line point by point isn't enough if the voice goes the
    # opposite way (e.g. a short sắc like "đắt" only rises ~2 st, so a fall can stay in the band).
    # Compare the change from the early vowel (points 3-4, after the consonant) to the end.
    def change(c):
        a_, b_ = c[2:4][~np.isnan(c[2:4])], c[-2:][~np.isnan(c[-2:])]
        return float(b_.mean() - a_.mean()) if a_.size and b_.size else None
    nat_change, my_change = change(N), change(shifted)
    wrong_way = (nat_change is not None and my_change is not None and abs(nat_change) >= DIRECTION_NATIVE_ST
                 and my_change * np.sign(nat_change) <= -DIRECTION_LEARNER_ST)
    summary = [{
        "points": f"{r[0] + 1}-{r[-1] + 1}" if len(r) > 1 else str(r[0] + 1),
        "part": _region(r),
        "direction": "too high" if diff[r[0]] > 0 else "too low",
        "max_semitones": round(float(np.max(np.abs(diff[r]))), 1),
    } for r in runs]
    if wrong_way:
        summary.append({"points": "3-10", "part": "whole syllable",
                        "direction": "falling instead of rising" if nat_change > 0 else "rising instead of falling",
                        "max_semitones": round(abs(my_change), 1)})
    return shifted, summary


def _r(values, nd=1):
    return [None if v is None or np.isnan(v) else round(float(v), nd) for v in values]


def _scaled(contour, scale):
    """Stretch a contour (semitones re the speaker's average) to the native pitch range."""
    return [None if v is None else v * scale for v in contour]


def compare(attempt_path, target_text, learner_f0_avg, reference, range_scale=1.0, learner_ngang_ms=None):
    """Compare one recording with the reference for target_text.
    range_scale (from calibration) stretches the learner's pitch movements to the native range."""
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
        mine["contour_semitones_10pt"] = _scaled(mine["contour_semitones_10pt"], range_scale)
        shifted, outside = _compare_contour(mine["contour_semitones_10pt"],
                                            nat["contour_mean"], nat["contour_tolerance"])
        lo, hi = nat["duration_ms_range"]
        lo, hi = lo * (1 - DURATION_MARGIN), hi * (1 + DURATION_MARGIN)
        dur_off = not lo <= mine["duration_ms"] <= hi
        if nat["tone"] == "nặng" and len(words) > 1:
            # In a phrase, length can't fail a nặng. Syllable edges in connected speech are
            # unreliable, especially around silent closures (the native "được" in "Có trả bằng
            # thẻ được không?" is stored as 50-90 ms, about a third of its real length), and a
            # second native speaker was failed on length alone. The pitch shape still counts.
            dur_off = False
            hi = float("inf")
        elif nat["tone"] == "nặng":                   # single word: only "too long" matters, vs the learner
            limit = (NANG_MAX_RATIO * learner_ngang_ms if learner_ngang_ms
                     else NANG_FALLBACK * nat["duration_ms_range"][1])
            dur_off = mine["duration_ms"] > limit
            hi = limit

        heard = [v is not None for v in mine["contour_semitones_10pt"]]
        tone = nat["tone"]
        need = MIN_HEARD_POINTS_CREAKY if tone in ("nặng", "hỏi", "ngã") else MIN_HEARD_POINTS
        # rising tones are judged on their end, so it must have been heard; nặng/hỏi often end in a
        # creak or glottal stop with no clear pitch, which is normal
        enough = sum(heard) >= need and (any(heard[7:]) or tone not in ("sắc", "ngã"))
        if shifted is None:
            verdict = "not measurable"                # whisper / too little pitch: don't blame learner
        elif mine.get("align_confidence") is not None and mine["align_confidence"] < tf.ALIGN_MIN_CONFIDENCE:
            verdict = "not measurable"                # the aligner couldn't place this syllable
        elif not enough:
            # Too little of the syllable was heard (usually the end, where rises and falls happen).
            # Don't pass or fail a tone on half a line: call it unclear and show what was heard.
            verdict = "not measurable"
        elif outside or (dur_off and nat["tone"] == "nặng" and mine["duration_ms"] > hi):
            # length only counts for nặng (short and clipped); a longer or shorter syllable is
            # normal for learners and doesn't change which tone it is
            verdict = "differs"
        else:
            verdict = "matches native"
        entry = {"word_index": i, "syllable": word, "expected_tone": nat["tone"], "result": verdict}
        result["syllables"].append(entry)
        if shifted is None:
            continue

        evidence = {
            "your_contour": _r(shifted),
            "your_contour_unshifted": _r(mine["contour_semitones_10pt"]),   # re learner's own average
            "native_contour": _r(nat["contour_mean"]),
            "native_tolerance": _r([None if t is None else max(t, MIN_TOLERANCE_ST) for t in nat["contour_tolerance"]]),
            "outside_native_range": [
                f"points {o['points']} ({o['part']}), {o['direction']} by up to {o['max_semitones']} semitones"
                for o in outside] or "none",
            "duration_ms": {"yours": mine["duration_ms"],
                            "native_range": nat["duration_ms_range"],
                            "outside_native_range": dur_off},
            "voicing_break": {"yours": bool(mine["unvoiced_mid_syllable"]),
                              "native_takes": nat["voicing_break"]},
        }
        entry["evidence"] = evidence                  # kept for every measurable syllable
        if verdict != "differs":
            continue
        result["detected_differences"].append({
            "word_index": i, "expected": word, "heard": None, "category": "tone",
            "expected_tone": nat["tone"], "source": "acoustic", "evidence": evidence})
    return result


def compare_audio_reference(attempt_path, target_text, learner_f0_avg, reference_audio_path):
    """Compare a learner recording directly with the matching native prompt audio."""
    words = tf.syllables_from_text(target_text)
    reference_f0_avg = tf.utterance_f0_avg(str(reference_audio_path), len(words))
    if reference_f0_avg is None:
        return {
            "target_text": target_text,
            "reference_phrase": target_text,
            "learner_f0_avg_hz": round(float(learner_f0_avg), 1),
            "syllables": [
                {"word_index": i, "syllable": word, "result": "not measurable"}
                for i, word in enumerate(words)
            ],
            "detected_differences": [],
            "note": "reference audio has no measurable pitch",
        }

    reference_features = tf.extract(
        str(reference_audio_path), reference_f0_avg, words=words
    )
    phrase = {
        "num": target_text,
        "text": target_text,
        "syllables": [
            {
                "syllable": word,
                "tone": _tone(word),
                "contour_mean": feature["contour_semitones_10pt"],
                "contour_tolerance": [CONTOUR_TOLERANCE_ST] * 10,
                "duration_ms_range": [
                    feature["duration_ms"],
                    feature["duration_ms"],
                ],
                "voicing_break": "yes" if feature["unvoiced_mid_syllable"] else "no",
            }
            for word, feature in zip(words, reference_features)
        ],
    }
    return compare(
        attempt_path,
        target_text,
        learner_f0_avg,
        {_key(target_text): phrase},
    )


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
