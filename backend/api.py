import os
import re
import shutil
import subprocess
import tempfile
import traceback
from concurrent.futures import ThreadPoolExecutor
import time
import uuid
import unicodedata
import wave
from contextlib import asynccontextmanager
from functools import lru_cache
from datetime import datetime, timezone
import json
from pathlib import Path
from threading import Lock
from typing import Literal

import numpy as np

from pydantic import BaseModel
from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from calibration import CALIB_WORDS, CalibrationError, calibrate
import reference_recording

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

# Native speaker reference: reference/reference_final.json holds the speaker's mean
# contour and tolerance per syllable over 2-3 takes; the clips (reference-clips/,
# outside the repo - participant audio is never committed) are the model audio.
# Practice-list prompt ids are "native_<phrase number>", e.g. native_013.
# Playing the native reference speaker's recordings to learners is OFF unless NATIVE_AUDIO_PLAYBACK=1:
# their consent form says only the research team will listen to them. Turn it on only with written
# agreement from the speaker (and the supervisor's OK). The pitch check doesn't need playback.
NATIVE_AUDIO_PLAYBACK = os.getenv("NATIVE_AUDIO_PLAYBACK") == "1"
# Developer testing only: set SAVE_DEBUG_AUDIO=1 to keep a copy of each recording in vietnam/debug-audio
# (outside the repo). Leave it unset for participants - their audio must not be kept.
DEBUG_AUDIO_DIR = (Path(__file__).resolve().parent.parent.parent / "debug-audio") if os.getenv("SAVE_DEBUG_AUDIO") else None
NATIVE_PROMPT = re.compile(r"^native_(\d{3})$")
REFERENCE_CLIPS = Path(os.getenv(
    "REFERENCE_CLIPS_DIR", Path(__file__).resolve().parent.parent.parent / "reference-clips"))
# Survey answers (one JSON line per answer, one file per session) are saved outside the repo:
# the repo is public and participant data must never be committed.
SURVEY_DIR = Path(os.getenv(
    "SURVEY_DIR", Path(__file__).resolve().parent.parent.parent / "survey-responses"))
MODEL_AUDIO_ROUND = "round1"         # round 1 is the cleanest recording (never excluded for noise)


@lru_cache(maxsize=1)
def native_reference():
    """The native speaker's reference, loaded once. Empty if the file is missing."""
    from compare import load_reference
    try:
        return load_reference()
    except (OSError, ValueError):
        return {}


_PIPELINE = None


def pipeline_version():
    """What judged an attempt, stamped on each one for the study log: the code version (git
    commit, '+changes' if files were edited since), the reference used and its build date, how
    phrases were cut, and the main settings. Worked out once per server start."""
    global _PIPELINE
    if _PIPELINE is None:
        import json
        import tone_features
        from compare import REFERENCE, MIN_TOLERANCE_ST

        def git(*args):
            try:
                out = subprocess.run(["git", *args], cwd=Path(__file__).parent,
                                     capture_output=True, text=True, timeout=5)
                return out.stdout.strip() if out.returncode == 0 else None
            except (OSError, subprocess.SubprocessError):
                return None
        commit = git("rev-parse", "--short", "HEAD") or "unknown"
        if git("status", "--porcelain", "--untracked-files=no", "--", "."):
            commit += "+changes"
        try:
            ref = json.loads(Path(REFERENCE).read_text(encoding="utf-8"))
            built = ref.get("built")
        except (OSError, ValueError):
            built = None
        _PIPELINE = {
            "code": commit,
            "reference": f"{Path(REFERENCE).parent.name} (built {built})",
            "segmenter": tone_features.segmenter_in_use(),
            "settings": f"tolerance floor {MIN_TOLERANCE_ST} st, pitch grid {tone_features.PITCH_RESOLUTION} st",
        }
    return _PIPELINE


# Single-word tone drills (ma/ta/la x 6 tones = phrases 34-51): pitch check only, no ASR or LLM.
TONE_DRILL = re.compile(r"^native_0(3[4-9]|4\d|5[01])$")
TONE_NAMES = {          # tone -> short plain-English name
    "ngang": "level", "sắc": "rising", "huyền": "low falling",
    "hỏi": "dipping", "ngã": "broken rising", "nặng": "low, short and heavy",
}
TONE_SHAPES = {         # what the native tone does, in a learner's words
    "ngang": "stays flat the whole way",
    "sắc": "starts in the middle and goes up at the end",
    "huyền": "starts a little low and slowly goes down",
    "hỏi": "dips down and then comes back up a little",
    "ngã": "goes up, with a little catch in the middle",
    "nặng": "drops quickly and stops short",
}
TONE_STEPS = {         # step-by-step practice for each tone; {w} is the word
    "ngang": ["Say '{w}' and hold it like singing one steady note.",
              "Keep the same note from start to finish. Don't let it drop at the end.",
              "Say it at your normal speaking height, not high or low."],
    "sắc": ["Start '{w}' at your normal speaking height.",
            "Slide your voice up at the end, like asking 'huh?' in surprise.",
            "Exaggerate the rise at first, then make it smaller."],
    "huyền": ["Start '{w}' a little lower than normal.",
              "Let your voice slowly sink, like a relaxed sigh.",
              "Keep it soft. Don't push or cut the sound off."],
    "hỏi": ["Start '{w}' at your normal speaking height.",
            "Let your voice dip down, like a doubtful 'hmm?'.",
            "In Northern Vietnamese it only comes back up a little. The dip is the important part."],
    "ngã": ["Start '{w}' a little above your normal height.",
            "In the middle, briefly catch your voice in your throat (a tiny break).",
            "Then jump up higher to finish."],
    "nặng": ["Start '{w}' low.",
             "Drop quickly and stop the sound suddenly, like a short 'uh!'.",
             "Keep it short. The sudden stop is the important part."],
}
PARTS = (("Beginning", 0, 3), ("Middle", 3, 7), ("End", 7, 10))
SHAPE_STEP_ST = 1.5     # a change bigger than this (semitones) is something a listener hears


def _shape(contour):
    """Describe a 10-point pitch contour as a learner would hear it."""
    c = _arr(contour)
    start, mid, end = (np.nanmean(c[a:b]) for a, b in ((0, 3), (3, 7), (7, 10)))
    if np.isnan([start, mid, end]).any():
        return None
    up_end, down_end = end - mid > SHAPE_STEP_ST, mid - end > SHAPE_STEP_ST
    up_mid, down_mid = mid - start > SHAPE_STEP_ST, start - mid > SHAPE_STEP_ST
    if down_mid and up_end:
        return "dipped down and came back up"
    if up_mid and down_end:
        return "went up and then came down"
    if end - start > SHAPE_STEP_ST:
        return "went up"
    if start - end > SHAPE_STEP_ST:
        return "went down"
    return "stayed fairly flat"


HEIGHT_WEIGHT = 0.5   # how much overall voice height counts, only for huyền vs nặng
FALLING_PAIR = {"huyền", "nặng"}   # same falling shape; nặng sits higher and drops less


def _tone_distances(contour, word, unshifted=None):
    """How far the attempt is from each of the six native tones on the same syllable
    (e.g. ta, tá, tà, tả, tã, tạ). Returns {tone: (word with that tone, shape distance, height distance)}.
    Shape ignores how high the voice is; height (re the speaker's own average) is only reliable
    enough to separate huyền from nặng, because learners say single words at varying heights."""
    from compare import TONE_MARKS, _key, _tone
    base = "".join(ch for ch in unicodedata.normalize("NFD", word) if ch not in TONE_MARKS)
    me = _arr(contour)
    raw = _arr(unshifted) if unshifted is not None else None
    me[:2] = np.nan                                  # skip the consonant onset
    if raw is not None:
        raw[:2] = np.nan
    out = {}
    for mark in ["", *TONE_MARKS]:
        candidate = unicodedata.normalize("NFC", base + mark)
        ref = native_reference().get(_key(candidate))
        if ref is None:
            continue
        nat = _arr(ref["syllables"][0]["contour_mean"])
        ok = ~np.isnan(me) & ~np.isnan(nat)
        if ok.sum() < 5:
            continue
        a, b = me[ok] - me[ok].mean(), nat[ok] - nat[ok].mean()
        shape = float(np.mean(np.abs(a - b)))
        height = 0.0
        if raw is not None:
            okh = ~np.isnan(raw) & ~np.isnan(nat)
            if okh.sum() >= 5:
                height = abs(float(raw[okh].mean() - nat[okh].mean()))
        out[_tone(candidate)] = (candidate, shape, height)
    return out


def _cost(d, tone):
    """Shape distance, plus height only when choosing within the falling pair."""
    return d[tone][1] + (HEIGHT_WEIGHT * d[tone][2] if tone in FALLING_PAIR else 0.0)


def _best_tone(d):
    """Closest tone by shape; if that is huyền or nặng, settle between the two using height too."""
    best = min(d, key=lambda t: d[t][1])
    if best in FALLING_PAIR:
        pair = [t for t in FALLING_PAIR if t in d]
        best = min(pair, key=lambda t: _cost(d, t))
    return best


def _gate_or_closest(diff, evidence, word):
    """(word, tone) it sounded like: the tone the drill check named, else the closest by shape."""
    tone = diff.get("sounded_like")
    if tone:
        from compare import TONE_MARKS
        mark = {v: k for k, v in TONE_MARKS.items()}.get(tone, "")
        base = "".join(ch for ch in unicodedata.normalize("NFD", word) if ch not in TONE_MARKS)
        return unicodedata.normalize("NFC", base + mark), tone
    return _closest_tone(evidence["your_contour"], word, evidence.get("your_contour_unshifted"))


def _closest_tone(contour, word, unshifted=None):
    """(word, tone) of the native tone the attempt sounds most like, or None."""
    d = _tone_distances(contour, word, unshifted)
    if not d:
        return None
    tone = _best_tone(d)
    return d[tone][0], tone


def _arr(values):
    return np.array([np.nan if v is None else v for v in values], dtype=float)


def _movement(c):
    """What the voice does across a stretch of the contour, in plain words."""
    c = c[~np.isnan(c)]
    if len(c) < 2:
        return None
    change = c[-1] - c[0]
    return "goes up" if change > 1 else "goes down" if change < -1 else "stays level"


def _part_by_part(evidence):
    """Beginning / middle / end compared with the native speaker, without numbers."""
    me, nat, tol = _arr(evidence["your_contour"]), _arr(evidence["native_contour"]), _arr(evidence["native_tolerance"])
    lines = []
    for name, a, b in PARTS:
        diff = np.nanmean(me[a:b] - nat[a:b])
        allow = max(float(np.nanmean(tol[a:b])), 1.5)
        if np.isnan(diff):
            continue
        if abs(diff) <= allow:
            lines.append(f"• {name}: good, like the native speaker.")
            continue
        size = "much " if abs(diff) > 2 * allow else "a little "
        side = "higher" if diff > 0 else "lower"
        nat_move = _movement(nat[max(a - 1, 0):b])
        hint = f" Here the native voice {nat_move}." if nat_move else ""
        lines.append(f"• {name}: {size}{side} than the native speaker.{hint}")
    return lines


def _extra_checks(evidence, tone):
    """Length and voice-catch notes, only where they matter for the tone."""
    lines = []
    dur = evidence["duration_ms"]
    if dur["outside_native_range"]:
        long_ = dur["yours"] > dur["native_range"][1]
        if tone == "nặng" and long_:
            lines.append("• Length: too long. Nặng is short and stops suddenly.")
        elif not long_:
            lines.append("• Length: a bit short. Hold the vowel a little longer so the tone has time to show.")
    vb = evidence["voicing_break"]
    try:
        x, y = (int(n) for n in str(vb["native_takes"]).split("/"))
        native_breaks = y > 0 and x / y >= 0.5
    except ValueError:
        native_breaks = False
    if tone in ("ngã", "nặng") and native_breaks and not vb["yours"]:
        lines.append(f"• Voice catch: native speakers briefly catch their voice in {tone}. We didn't hear that in yours.")
    return lines


def drop_if_misaligned(acoustic_result, target_text, transcript):
    """If the learner skipped or added a word, the phrase is cut into the wrong syllables and every
    tone after the slip is compared with the wrong word. Then don't judge tones from the pitch at all
    (they become "unclear"); the transcript feedback about the missing or extra word still applies."""
    if not acoustic_result or not acoustic_result.get("syllables"):
        return acoustic_result
    clean = lambda w: w.strip(".,!?;:\"' ")
    n_target = len([w for w in target_text.split() if clean(w)])
    n_heard = len([w for w in transcript.split() if clean(w)])
    if n_target <= 1 or n_heard == n_target:
        return acoustic_result
    for syl in acoustic_result["syllables"]:
        syl["result"] = "not measurable"
    acoustic_result["detected_differences"] = []
    acoustic_result["note"] = "word count differs from the target - tones not checked from pitch"
    return acoustic_result


def _key_point(contour, tone):
    """The one most useful thing to say, for patterns learners often produce."""
    c = _arr(contour)
    if np.isnan(c[:2]).all() or np.isnan(c[-2:]).all() or np.isnan(c[2:8]).all():
        return None
    start, low, end = np.nanmean(c[:2]), np.nanmin(c[2:8]), np.nanmean(c[-2:])
    if tone == "hỏi" and start - low >= 1.5 and end - start > TEXTBOOK_HOI_MAX_RISE:
        return ("The dip was good, but the voice came back up much higher than where it started, like an "
                "English question ('small?'). For hỏi, after the dip only come back up a little, or not at all.")
    if tone in ("huyền", "nặng") and end - low >= 2.0:
        return "The voice went down, then rose again at the end. Keep it low right to the end."
    if tone == "ngang" and abs(end - start) > 2.0:
        return f"The voice {'rose' if end > start else 'fell'} through the word. Ngang stays on one steady note."
    return None


def plain_english_evidence(acoustic_result):
    """Swap the numeric pitch evidence for learner-friendly notes before it goes to the LLM."""
    for d in (acoustic_result or {}).get("detected_differences", []):
        ev, tone, word = d["evidence"], d["expected_tone"], d["expected"]
        mine = _shape(ev["your_contour"])
        d["evidence"] = {
            "pitch_check": "the tone did NOT match the native speaker",
            "what_the_learner_did": f"their voice {mine}" if mine else "unclear",
            "what_the_tone_should_do": f"the {tone} ({TONE_NAMES.get(tone, tone)}) tone {TONE_SHAPES.get(tone, '')}",
            "part_by_part": [line.lstrip("• ") for line in _part_by_part(ev) + _extra_checks(ev, tone)],
            "practice_steps": [st.format(w=word) for st in TONE_STEPS.get(tone, [])],
        }
        key = _key_point(ev["your_contour"], tone)
        if key:
            d["evidence"]["key_point"] = key
    return acoustic_result


TONE_GATE_ST = 0.3   # a "match" only stands if no other tone on the same syllable is closer by more than this


TONE_GATE_ST = 0.3   # a "match" only stands if no other tone on the same syllable is closer by more than this


NGA_LOW_START_ST = -1.0   # early vowel: native ngã ~+1 st, sắc ~-3 st (re the speaker's average)
NANG_HEIGHT_MARGIN_ST = 1.5   # nặng sits ~3 st higher than huyền; closer to huyền by this much = said like huyền


def _start_height(unshifted):
    """Early part of the vowel (points 3-4, after the consonant onset), re the speaker's own average."""
    v = _arr(unshifted or [])[2:4]
    v = v[~np.isnan(v)]
    return float(v.mean()) if v.size else None


def _mean_height(unshifted):
    v = _arr(unshifted or [])[2:]                    # skip the consonant onset
    v = v[~np.isnan(v)]
    return float(v.mean()) if v.size else None


def _flag(result, syl, ev, sounded_like=None):
    syl["result"] = "differs"
    result["detected_differences"].append({
        "word_index": syl["word_index"], "expected": syl["syllable"], "heard": None,
        "category": "tone", "expected_tone": syl["expected_tone"], "source": "acoustic",
        "evidence": ev, "closer_to_other_tone": True, "sounded_like": sounded_like})


# (tone it sounded like, target tone) -> the cue that tells them apart, in plain words
SISTER_CUES = {
    ("sắc", "ngã"): "Ngã starts high, above your normal voice. Yours started low, like sắc.",
    ("huyền", "nặng"): "Nặng sits higher and stops short. Yours went as low as huyền.",
    ("nặng", "huyền"): "Huyền is longer and sinks lower. Yours was short and high, like nặng.",
}


def _drops_at_end(contour):
    """Voice falls sharply on the last point after rising: the English 'statement' ending."""
    c = _arr(contour)
    return not np.isnan(c[-2:]).any() and c[-2] - c[-1] >= 2.0 and c[-2] - np.nanmin(c[:7]) >= 2.0


def _lifts_at_end(contour):
    """A falling tone whose last points bounce back up from its low point."""
    c = _arr(contour)
    if np.isnan(c[-3:]).all() or np.isnan(c[3:8]).all():
        return False
    low_i = 3 + int(np.nanargmin(c[3:8]))
    return np.nanmax(c[low_i + 1:]) - c[low_i] >= 1.0 if low_i < 9 else False


TEXTBOOK_HOI_MAX_RISE = 2.5


def accept_textbook_hoi(result):
    """hỏi said the textbook way (dip, then back up) is fine in Northern speech, even though our
    native speaker's hỏi mostly falls. Applies to every word, not just the drills."""
    for syl in (result or {}).get("syllables", []):
        ev = syl.get("evidence")
        if syl.get("expected_tone") == "hỏi" and syl["result"] == "differs" and ev and _is_textbook_hoi(ev["your_contour"]):
            syl["result"] = "matches native"
            syl["textbook_hoi"] = True
            result["detected_differences"] = [d for d in result["detected_differences"]
                                              if d["word_index"] != syl["word_index"]]
    return result


def _is_textbook_hoi(contour):
    """Dips clearly, then comes back up only part of the way (a sắc rises well above its start)."""
    c = _arr(contour)
    start, low, end = np.nanmean(c[:2]), np.nanmin(c[2:8]), np.nanmean(c[-2:])
    if np.isnan([start, low, end]).any():
        return False
    # a textbook hỏi may come back a little above its start; a sắc rises 3.5+ st above its start
    return start - low >= 1.5 and end - low >= 1.0 and end - start <= TEXTBOOK_HOI_MAX_RISE


def _tone_gate(result):
    """Second check for single-word drills, on top of the tolerance band.

    1. Shape: the attempt must not be clearly closer (by shape) to a different, unrelated tone.
    2. Sister tones with the same shape are told apart only in the direction learners get wrong,
       and only with clear evidence, so a correct tone said a bit high or low isn't rejected:
       - ngã said like sắc: started low instead of high.
       - nặng said like huyền: sat as low as huyền.
    3. hỏi said the textbook way (dip, then rise) is accepted; it is fine in Northern speech even
       though our native speaker's hỏi mostly falls.
    """
    accept_textbook_hoi(result)
    for syl in result["syllables"]:
        ev = syl.get("evidence")
        if ev is None:
            continue
        target = syl["expected_tone"]

        if syl["result"] != "matches native" or syl.get("textbook_hoi"):
            continue

        d = _tone_distances(ev["your_contour"], syl["syllable"])     # shape only
        if target not in d:
            continue
        best = min(d, key=lambda t: d[t][1])
        sisters = {frozenset({"sắc", "ngã"}), frozenset({"huyền", "nặng"}), frozenset({"huyền", "hỏi"})}
        if best != target and frozenset({best, target}) not in sisters and d[target][1] - d[best][1] > TONE_GATE_ST:
            _flag(result, syl, ev, best)
            continue

        raw = ev.get("your_contour_unshifted")
        if target == "ngã" and "sắc" in d:
            start = _start_height(raw)
            if start is not None and start < NGA_LOW_START_ST and d["sắc"][1] <= d["ngã"][1]:
                _flag(result, syl, ev, "sắc")
        elif target == "nặng" and "huyền" in d:
            h = _mean_height(raw)
            nat = {t: float(np.nanmean(_arr(native_reference()[_key_for(d[t][0])]["syllables"][0]["contour_mean"])))
                   for t in ("nặng", "huyền")}
            long_ = ev["duration_ms"]["yours"] > 1.3 * native_reference()[_key_for(d["nặng"][0])]["syllables"][0]["duration_ms_range"][1]
            if h is not None and long_ and abs(h - nat["nặng"]) - abs(h - nat["huyền"]) > NANG_HEIGHT_MARGIN_ST:
                _flag(result, syl, ev, "huyền")
        elif target == "huyền" and "nặng" in d:
            # nặng said for huyền: needs BOTH a nặng-like height AND nặng-like shortness,
            # so a huyền that is just said higher than usual is still accepted
            h = _mean_height(raw)
            nat_ref = {t: native_reference()[_key_for(d[t][0])]["syllables"][0] for t in ("nặng", "huyền")}
            nat = {t: float(np.nanmean(_arr(r["contour_mean"]))) for t, r in nat_ref.items()}
            short = ev["duration_ms"]["yours"] < 0.5 * (nat_ref["nặng"]["duration_ms_mean"] + nat_ref["huyền"]["duration_ms_mean"])
            if h is not None and short and abs(h - nat["huyền"]) - abs(h - nat["nặng"]) > NANG_HEIGHT_MARGIN_ST + 0.5:
                _flag(result, syl, ev, "nặng")
    return result


def _key_for(word):
    from compare import _key
    return _key(word)


def tone_check(acoustic_result):
    """Per-word tone result for the end-of-session summary: right / wrong / unclear,
    what the learner's voice did and (single words only) which tone it sounded like."""
    out = []
    for syl in (acoustic_result or {}).get("syllables", []):
        if "expected_tone" not in syl:
            continue
        result = {"matches native": "right", "differs": "wrong"}.get(syl["result"], "unclear")
        entry = {"word_index": syl["word_index"], "syllable": syl["syllable"],
                 "tone": syl["expected_tone"], "result": result}
        ev = syl.get("evidence")
        if ev is not None:
            entry["your_shape"] = _shape(ev["your_contour"])
            # for the pitch picture: learner (moved to the native height) vs native average and band
            entry["your_contour"] = ev["your_contour"]
            entry["native_contour"] = ev["native_contour"]
            entry["native_tolerance"] = ev["native_tolerance"]
            if result == "wrong":
                diff = next((x for x in (acoustic_result or {}).get("detected_differences", [])
                             if x["word_index"] == syl["word_index"]), {})
                closest = _gate_or_closest(diff, ev, syl["syllable"])
                if closest and closest[1] != syl["expected_tone"]:
                    entry["sounded_like"] = closest[1]
        out.append(entry)
    return out


def tone_drill_feedback(result):
    """Turn compare()'s verdict for one syllable into feedback a learner can act on."""
    if not result["syllables"]:
        return {"summary": "There is no native recording for this word yet, so we couldn't check it.",
                "items": [], "acoustic": None}
    syl = result["syllables"][0]
    word, tone = syl["syllable"], syl["expected_tone"]
    label = f"{tone} ({TONE_NAMES.get(tone, 'tone')})"
    good = {"summary": f"Nice! Your '{word}' sounds like the native {label} tone: "
                       f"your voice {TONE_SHAPES.get(tone, 'had the right shape')}, just like the native speaker.",
            "items": [], "acoustic": None}

    if syl["result"] == "matches native":
        ev = syl.get("evidence")
        if ev and _lifts_at_end(ev["your_contour"]) and tone in ("nặng", "huyền"):
            how = "stop it suddenly while it's still low" if tone == "nặng" else "let it stay low until the sound fades"
            return {**good, "summary": good["summary"] + f" One thing to polish: your voice lifted a little right"
                    f" at the end. Keep it from bouncing back up: {how}."}
        if ev and _drops_at_end(ev["your_contour"]) and tone in ("sắc", "ngã"):
            return {**good, "summary": good["summary"] + " One thing to polish: your voice dropped right as you"
                    " finished. Keep it up until the sound stops, without the falling ending English words have."}
        if ev and ev["duration_ms"]["outside_native_range"] and ev["duration_ms"]["yours"] > ev["duration_ms"]["native_range"][1]:
            return {**good, "summary": good["summary"] + " You held it a little longer than the native speaker, but that's fine."}
        return good
    if syl["result"] == "not measurable":
        return {"summary": "We couldn't measure this one, so there's no mark for it either way. It may have been too short or quiet to check: try again a little slower and hold the vowel.",
                "items": [], "acoustic": None}

    diff = result["detected_differences"][0]
    evidence = diff["evidence"]
    pitch_off = evidence["outside_native_range"] != "none" or diff.get("closer_to_other_tone", False)
    extra = _extra_checks(evidence, tone)
    dur = evidence["duration_ms"]
    if not pitch_off and not extra:
        # pitch right; only a longer vowel, which doesn't matter here
        note = " You held it a little longer than the native speaker, but that's fine." if dur["outside_native_range"] else ""
        return {**good, "summary": good["summary"] + note}

    lines = []
    if pitch_off:
        mine = _shape(evidence["your_contour"])
        closest = _gate_or_closest(diff, evidence, word)
        if closest and closest[1] != tone:
            summary = (f"Close! Your '{word}' sounded more like '{closest[0]}' "
                       f"({TONE_NAMES.get(closest[1], closest[1])}) than '{word}' ({TONE_NAMES.get(tone, tone)}).")
        else:
            summary = f"Close! Your '{word}' was nearly the native {label} tone."
        if mine:
            lines.append(f"What we heard: your voice {mine}.")
        cue = SISTER_CUES.get((diff.get("sounded_like"), tone))
        if cue:
            lines.append(cue)
        lines.append(f"What it should do: the {tone} tone {TONE_SHAPES.get(tone, 'has its own shape')}.")
        parts = _part_by_part(evidence)
        if any(not p.split(": ", 1)[1].startswith("good") for p in parts):
            lines += ["", "Part by part:"] + parts
        lines += ([""] if extra and lines[-1] != "" and not lines[-1].startswith("•") else []) + extra
    else:
        closest = _gate_or_closest(diff, evidence, word)
        if tone == "nặng" and closest and closest[1] == "huyền":
            summary = f"Almost! Your '{word}' sounded a bit like '{closest[0]}' (low falling). Nặng should be shorter and stop suddenly."
        else:
            summary = f"Almost! The pitch of your '{word}' was right, with one small thing to fix."
        lines += extra

    steps = [st.format(w=word) for st in TONE_STEPS.get(tone, [])]
    tip = "\n".join(f"{n}. {st}" for n, st in enumerate(steps, 1))
    tip += "\nPlay the native audio above, then copy it."

    return {
        "summary": summary,
        "items": [{"word_index": 0, "expected": word, "heard": None, "category": "tone",
                   "explanation": "\n".join(lines), "tip": "\n" + tip,
                   "estimated_from_transcript": False}],
        "acoustic": None,
    }


@asynccontextmanager
async def lifespan(_app):
    if os.getenv("SKIP_WARM_UP") != "1":      # SKIP_WARM_UP=1: no models loaded (just recording reference speakers)
        warm_up()          # defined below; runs once when the server starts
    yield


app = FastAPI(title="Vietnamese Pronunciation Tutor API", lifespan=lifespan)
app.include_router(reference_recording.router)   # developer-only, off unless ENABLE_REFERENCE_RECORDING=1
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_origin_regex=r"^(?:https?://(?:localhost|127\.0\.0\.1)(?::\d+)?|https://.*\.trycloudflare\.com)$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sessions = {}
attempts = {}
attempts_lock = Lock()
survey_lock = Lock()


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


# The pitch check runs in a background thread while PhoWhisper transcribes (they are independent),
# so a phrase takes about as long as the slower of the two instead of both added together.
_PITCH_POOL = ThreadPoolExecutor(max_workers=2)


def process_attempt(attempt_id, source_path, target_text, session_id, prompt_id):
    wav_path = None
    reference_wav_path = None
    pitch_future = None
    started = time.perf_counter()
    try:
        from transcribe import analyse
        from compare import compare, compare_audio_reference
        from feedback import (apply_recognition_leniency, combine_differences, get_feedback,
                              local_feedback)
        import tone_features

        with attempts_lock:
            attempts[attempt_id]["status"] = "transcribing"

        wav_path = Path(source_path).with_name("normalized.wav")
        convert_to_wav(source_path, wav_path)
        if DEBUG_AUDIO_DIR:                   # developer testing only (off by default): keep a copy
            DEBUG_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%H%M%S")
            shutil.copy(wav_path, DEBUG_AUDIO_DIR / f"{stamp}_{prompt_id}.wav")

        duration = wav_duration_seconds(wav_path)
        if duration < MIN_DURATION_SECONDS:
            error_attempt(attempt_id, "AUDIO_TOO_SHORT", "The recording was too short.")
            return
        if duration > MAX_DURATION_SECONDS:
            error_attempt(attempt_id, "AUDIO_TOO_LONG", "The recording was longer than 5 seconds.")
            return
        from audio_quality import check as check_audio_quality
        problem = check_audio_quality(wav_path)   # too quiet / distorted / noisy: ask for a new take
        if problem:
            error_attempt(attempt_id, problem["code"], problem["message"])
            return

        learner_f0_avg = sessions.get(session_id, {}).get("f0_avg_hz")
        range_scale = sessions.get(session_id, {}).get("range_scale", 1.0)
        ngang_ms = sessions.get(session_id, {}).get("ngang_ms")
        if TONE_DRILL.match(prompt_id):
            # single-word tone drill: pitch check against the native speaker only (ASR is unreliable on one syllable)
            if learner_f0_avg is None:
                error_attempt(attempt_id, "NOT_CALIBRATED", "Single-word tone practice needs the voice check first.")
                return
            with attempts_lock:
                attempts[attempt_id]["status"] = "analysing"
            result = compare(str(wav_path), target_text, learner_f0_avg, native_reference(), range_scale, ngang_ms)
            with attempts_lock:
                attempts[attempt_id]["reference_source"] = f"native_reference_phrase_{result['reference_phrase']}"
                attempts[attempt_id]["status"] = "done"
                result = _tone_gate(result)
                drill = tone_drill_feedback(result)
                attempts[attempt_id]["feedback"] = {**drill, "play_native_audio": bool(drill["items"]),
                                                    "tone_check": tone_check(result)}
            return

        if learner_f0_avg is not None:        # start the pitch check now, alongside transcription
            pitch_future = _PITCH_POOL.submit(compare, str(wav_path), target_text, learner_f0_avg,
                                              native_reference(), range_scale, ngang_ms)
        asr = analyse(str(wav_path))
        asr_done = time.perf_counter()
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
        acoustic_result = None
        reference_source = None
        if learner_f0_avg is not None:
            # 1. The native speaker's reference (mean of 2-3 takes with a tolerance band), if the phrase is in it
            try:
                result = pitch_future.result()
            except Exception:                 # pitch check failed: carry on with transcript feedback
                traceback.print_exc()
                result = {"reference_phrase": None}
            if result["reference_phrase"] is not None:
                acoustic_result, reference_source = result, f"native_reference_phrase_{result['reference_phrase']}"
            # 2. otherwise the single prompt recording in Audio/, if there is one
            elif prompt_id in AUDIO_FILES:
                reference_wav_path = Path(source_path).with_name("reference.wav")
                convert_to_wav(AUDIO_DIRECTORY / AUDIO_FILES[prompt_id], reference_wav_path)
                acoustic_result = compare_audio_reference(
                    str(wav_path),
                    target_text,
                    learner_f0_avg,
                    str(reference_wav_path),
                )
                reference_source = f"prompt_audio_{AUDIO_FILES[prompt_id]}"
        if tone_features.segmenter_in_use() != "align":
            # energy dips can't tell where a skipped or extra word was; the aligner places each target
            # syllable itself (and marks ones it couldn't place as unclear), so it doesn't need this
            acoustic_result = drop_if_misaligned(acoustic_result, target_text, transcript)
        acoustic_result = accept_textbook_hoi(acoustic_result)
        pitch_done = time.perf_counter()
        from feedback import LLM_MODEL
        llm_model = sessions.get(session_id, {}).get("llm_model") or LLM_MODEL
        with attempts_lock:
            attempts[attempt_id]["reference_source"] = reference_source   # for the study log
            attempts[attempt_id]["llm_model"] = llm_model                  # which model wrote the feedback

        acoustic_result = plain_english_evidence(acoustic_result)
        differences = combine_differences(target_text, transcript, acoustic_result)
        word_conf = [w["confidence"] for w in asr.get("words", [])]
        differences = apply_recognition_leniency(differences, word_conf)
        if not differences:
            # nothing to explain: plain-code praise is instant, no need to wait for the LLM
            feedback, feedback_source = local_feedback(target_text, differences), "local_no_issues"
        else:
            try:
                feedback = get_feedback(target_text, "", transcript, confidence,
                                        detected_differences=differences, model=llm_model)["feedback"]
                feedback_source = "llm"
            except Exception:
                # network, key or overload problem: still give feedback from the same evidence
                traceback.print_exc()
                feedback, feedback_source = local_feedback(target_text, differences), "local_llm_failed"
        llm_done = time.perf_counter()
        with attempts_lock:
            attempts[attempt_id]["feedback_source"] = feedback_source       # for the study log
        from transcribe import asr_device
        print(f"attempt {attempt_id}: transcribe {asr_done - started:.1f}s ({asr_device()}), pitch {pitch_done - asr_done:+.1f}s "
              f"(parallel), feedback {llm_done - pitch_done:.1f}s [{feedback_source}], "
              f"total {llm_done - started:.1f}s", flush=True)
        acoustic_tone_indices = {
            item["word_index"]
            for item in (acoustic_result or {}).get("detected_differences", [])
        }
        for item in feedback["items"]:
            item["estimated_from_transcript"] = (
                item["word_index"] not in acoustic_tone_indices
            )
        feedback["acoustic"] = None
        feedback["tone_check"] = tone_check(acoustic_result)
        with attempts_lock:
            attempts[attempt_id]["status"] = "done"
            attempts[attempt_id]["feedback"] = feedback
    except Exception as exc:
        traceback.print_exc()   # show the real error in the backend terminal
        error_attempt(
            attempt_id,
            "ANALYSIS_FAILED",
            f"Could not analyse the recording: {exc}",
        )
    finally:
        if pitch_future is not None:          # never delete the audio while the pitch check reads it
            try:
                pitch_future.result()
            except Exception:
                pass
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


def warm_up():
    """Load PhoWhisper and run the pitch tracker once when the server starts, so the
    first recording doesn't wait for model loading (the frontend gives up at 45 s)."""
    import numpy as np
    import tone_features
    from transcribe import SAMPLE_RATE, warm_up as warm_up_asr

    print(f"PhoWhisper ready on {warm_up_asr()}", flush=True)       # cuda / mps (Mac GPU) / cpu
    print(f"Pipeline: {pipeline_version()}", flush=True)            # stamped on every attempt

    t = np.arange(SAMPLE_RATE // 2) / SAMPLE_RATE                  # 0.5 s, 200 Hz tone
    tone_features.pitch(0.1 * np.sin(2 * np.pi * 200 * t).astype(np.float32))

    if tone_features.segmenter_in_use() == "align":               # phrase aligner, if in use
        try:
            from align import warm_up as warm_up_aligner
            warm_up_aligner()
        except Exception as exc:
            print(f"warning: aligner not loaded ({exc}); phrases will use energy dips")


class SessionCreate(BaseModel):
    llm_model: str | None = None      # developer/demo only: which Claude model writes feedback


@app.post("/sessions", status_code=201)
async def create_session(body: SessionCreate | None = None):
    from feedback import LLM_MODELS
    llm_model = body.llm_model if body else None
    if llm_model is not None and llm_model not in LLM_MODELS:
        raise HTTPException(status_code=400, detail={
            "code": "INVALID_REQUEST", "message": f"llm_model must be one of {', '.join(LLM_MODELS)}"})
    session_id = f"sess_{uuid.uuid4().hex[:8]}"
    session = {"session_id": session_id, "created_at": utc_now()}
    if llm_model:
        session["llm_model"] = llm_model
    sessions[session_id] = session
    return session


@app.post("/sessions/{session_id}/calibration")
def calibrate_session(session_id: str, audio: list[UploadFile] = File(...)):
    """Learner reads ma, má, mà, mả, mã, mạ (one recording each, in that order).
    Stores their average pitch in the session for the acoustic tone comparison."""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Unknown session_id"})
    if len(audio) != len(CALIB_WORDS):
        raise HTTPException(status_code=400, detail={
            "code": "INVALID_REQUEST",
            "message": f"Send {len(CALIB_WORDS)} recordings in this order: {', '.join(CALIB_WORDS)}"})

    temporary_directory = tempfile.mkdtemp(prefix="vietnamese-tutor-calibration-")
    try:
        wav_paths = []
        for index, upload in enumerate(audio):
            audio_bytes = upload.file.read(MAX_AUDIO_BYTES + 1)
            if len(audio_bytes) > MAX_AUDIO_BYTES:
                raise HTTPException(status_code=413, detail={"code": "AUDIO_TOO_LARGE", "message": "Audio file is too large"})
            if not audio_bytes:
                raise HTTPException(status_code=400, detail={"code": "INVALID_REQUEST", "message": "Audio file is empty"})
            suffix = Path(upload.filename or "recording").suffix.lower() or ".wav"
            if suffix not in {".wav", ".webm", ".mp3", ".m4a", ".ogg", ".flac", ".mp4"}:
                raise HTTPException(status_code=415, detail={"code": "UNSUPPORTED_AUDIO", "message": "Unsupported audio format"})
            source_path = Path(temporary_directory) / f"input{index}{suffix}"
            source_path.write_bytes(audio_bytes)
            wav_path = Path(temporary_directory) / f"calibration{index}.wav"
            try:
                convert_to_wav(source_path, wav_path)
            except RuntimeError:
                raise HTTPException(status_code=415, detail={"code": "UNSUPPORTED_AUDIO", "message": "Could not read the audio"})
            wav_paths.append(wav_path)
        try:
            result = calibrate(wav_paths)
        except CalibrationError as exc:
            raise HTTPException(status_code=422, detail={"code": "CALIBRATION_FAILED", "message": str(exc)})
    except HTTPException:
        raise
    except Exception as exc:
        # Return a readable error (with CORS headers) instead of a bare crash the browser can't read.
        traceback.print_exc()
        raise HTTPException(status_code=500, detail={
            "code": "INTERNAL_ERROR", "message": f"Voice check failed on the server: {type(exc).__name__}: {exc}"})
    finally:
        shutil.rmtree(temporary_directory, ignore_errors=True)   # audio is not kept

    sessions[session_id]["f0_avg_hz"] = result["f0_avg_hz"]
    sessions[session_id]["range_scale"] = result["range_scale"]
    sessions[session_id]["ngang_ms"] = result.get("ngang_ms")
    return {"session_id": session_id, **result}


@app.get("/audio/{prompt_id}")
async def get_prompt_audio(prompt_id: str):
    match = NATIVE_PROMPT.match(prompt_id)
    if match:                                            # the native speaker's recording of that phrase
        if not NATIVE_AUDIO_PLAYBACK:
            # The reference speaker's consent covers analysing the recordings (pitch numbers) and
            # listening by the research team only - not playing them to learners.
            raise HTTPException(status_code=403, detail={
                "code": "PLAYBACK_DISABLED",
                "message": "Playback of the reference speaker's recordings is switched off (consent)."})
        audio_path = REFERENCE_CLIPS / MODEL_AUDIO_ROUND / f"{match.group(1)}.wav"
        if not audio_path.is_file():
            raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Audio file not found"})
        return FileResponse(audio_path, media_type="audio/wav")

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
    if prompt_id not in AUDIO_FILES and not NATIVE_PROMPT.match(prompt_id):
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
        "pipeline": pipeline_version(),
    }
    with attempts_lock:
        attempts[attempt_id] = attempt

    suffix = Path(audio.filename or "recording").suffix.lower() or ".wav"
    if suffix not in {".wav", ".webm", ".mp3", ".m4a", ".ogg", ".flac", ".mp4"}:
        raise HTTPException(status_code=415, detail={"code": "UNSUPPORTED_AUDIO", "message": "Unsupported audio format"})

    temporary_directory = tempfile.mkdtemp(prefix="vietnamese-tutor-")
    source_path = str(Path(temporary_directory) / f"input{suffix}")
    Path(source_path).write_bytes(audio_bytes)

    background_tasks.add_task(
        process_attempt, attempt_id, source_path, target_text, session_id, prompt_id
    )
    return {"attempt_id": attempt_id, "status": "uploading"}


class SurveyAnswer(BaseModel):
    session_id: str
    part: Literal["background", "item", "final"]
    answers: dict[str, str | int | None]
    list_id: str | None = None
    prompt_id: str | None = None      # item part: the word or phrase the answers are about
    attempt_id: str | None = None     # item part: the attempt whose feedback the learner rated


def _app_verdict(attempt_id):
    """What the app told the learner on that attempt, saved beside their rating of it."""
    with attempts_lock:
        attempt = attempts.get(attempt_id) if attempt_id else None
        if attempt is None:
            return None
        feedback = attempt.get("feedback") or {}
        return {
            "status": attempt.get("status"),
            "transcript": attempt.get("transcript"),
            "summary": feedback.get("summary"),
            "play_native_audio": feedback.get("play_native_audio"),
            "tone_check": feedback.get("tone_check"),
            "pipeline": attempt.get("pipeline"),
        }


@app.post("/survey", status_code=201)
def save_survey(body: SurveyAnswer):
    """Appends one survey answer to survey-responses/<session_id>.jsonl (outside the repo)."""
    if body.session_id not in sessions:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Unknown session_id"})
    if body.part == "item" and not body.prompt_id:
        raise HTTPException(status_code=400, detail={"code": "INVALID_REQUEST", "message": "prompt_id is required for item answers"})
    record = {
        "received_at": utc_now(),
        **body.model_dump(),
        "app_verdict": _app_verdict(body.attempt_id) if body.part == "item" else None,
    }
    with survey_lock:
        SURVEY_DIR.mkdir(parents=True, exist_ok=True)
        with open(SURVEY_DIR / f"{body.session_id}.jsonl", "a", encoding="utf-8") as file:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")
    return {"saved": True}


@app.get("/attempts/{attempt_id}")
async def get_attempt(attempt_id: str):
    with attempts_lock:
        attempt = attempts.get(attempt_id)
        if attempt is None:
            raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Attempt not found"})
        return dict(attempt)
