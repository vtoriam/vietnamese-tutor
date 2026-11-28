"""
Build the native-speaker reference set from long recordings, using tone_features.py
unchanged so the reference goes through exactly the same pipeline as learner audio.

One run = ONE speaker. Each input file is one round of the item list (e.g. 3 rounds).

  python build_reference.py "<folder with the speaker's .m4a/.wav rounds>" --out <output folder>

Keep --out OUTSIDE the git repo (participant audio must stay on UWA storage).

Steps (section numbers refer to the methodology):
  1. tone_features.load()                  - librosa resample 16 kHz + anti-alias, peak normalise (Eq 1-5)
  2. split the round into N_ITEMS items    - same short-time energy + T_d = alpha*E_noise (Eq 6-9),
                                             but gaps up to ITEM_GAP (300 ms) are merged so a phrase
                                             stays one item (60 ms gap is for syllables, below)
  3. save each item as a clip              - 500 ms of the recording's real leading silence + item
                                             (+/-100 ms), so segment() gets a true noise floor
  4. transcribe each clip (PhoWhisper)     - gives the text; Vietnamese writes one syllable per word,
                                             so the number of words = number of syllables
  5. speaker F0 average (Eq 12-13)         - tone_features.speaker_f0_avg() on the 12 calibration
                                             items (ma x6 + the six tone names) if they're in the set
  6. features
       single syllable -> tone_features.extract(clip) exactly as for learners
       phrase          -> split into syllables with the methodology's segmentation (60 ms gap merge),
                          adjusted to the syllable count, then the same features per syllable
  7. reference_set.json                    - items grouped across rounds: every take + mean contour/SD

Optional: put "<round file stem>.txt" next to a recording (one item per line, in the order read)
to use those texts instead of the PhoWhisper transcript.
"""
import argparse
import json
import math
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

import tone_features as tf
from transcribe import analyse

N_ITEMS = 100
ITEM_GAP = 30            # frames (300 ms): longer silences separate items
PAD_S = 0.1              # padding kept either side of an item
AUDIO_EXTS = {".wav", ".m4a", ".mp3", ".flac"}
CALIB = ["ma", "má", "mà", "mả", "mã", "mạ", "ngang", "sắc", "huyền", "hỏi", "ngã", "nặng"]


# ---------- segmentation helpers (identical logic to tone_features.segment) ----------
def frame_energy(y):
    frames = librosa.util.frame(y, frame_length=tf.WIN, hop_length=tf.HOP)
    return np.sum(frames ** 2, axis=0)


def noise_floor(energy):
    n_noise = (int(tf.NOISE_MS / 1000 * tf.SR) - tf.WIN) // tf.HOP + 1
    return float(np.median(energy[:n_noise]))


def find_runs(speech, max_gap):
    """Runs of True >= MIN_RUN frames, gaps <= max_gap merged. [start, end] inclusive frames."""
    runs, i = [], 0
    while i < len(speech):
        if speech[i]:
            j = i
            while j + 1 < len(speech) and speech[j + 1]:
                j += 1
            if j - i + 1 >= tf.MIN_RUN:
                runs.append([i, j])
            i = j + 1
        else:
            i += 1
    if not runs:
        return []
    merged = [runs[0]]
    for s, e in runs[1:]:
        if s - merged[-1][1] - 1 <= max_gap:
            merged[-1][1] = e
        else:
            merged.append([s, e])
    return merged


def force_count(runs, energy, n):
    """Merge closest neighbours / split longest at its quietest frame until len == n."""
    runs = [list(r) for r in runs]
    while len(runs) > n:
        gaps = [runs[i + 1][0] - runs[i][1] for i in range(len(runs) - 1)]
        i = int(np.argmin(gaps))
        runs[i][1] = runs[i + 1][1]
        del runs[i + 1]
    while 0 < len(runs) < n:
        i = int(np.argmax([e - s for s, e in runs]))
        s0, e0 = runs[i]
        L = e0 - s0
        if L < 2 * tf.MIN_RUN:
            break
        lo, hi = s0 + int(round(0.2 * L)), s0 + int(round(0.8 * L))
        cut = lo + int(np.argmin(energy[lo:hi + 1]))
        runs[i:i + 1] = [[s0, cut - 1], [cut + 1, e0]]
    return runs


def split_items(y, n_items):
    energy = frame_energy(y)
    e_noise = noise_floor(energy)
    runs = find_runs(energy > max(tf.ALPHA * e_noise, tf.MIN_ENERGY), ITEM_GAP)
    note = None
    if n_items and len(runs) != n_items:
        best = runs
        lo, hi = 1.0, 1e4                       # search the threshold scale for exactly n_items
        for _ in range(40):
            a = math.sqrt(lo * hi)
            r = find_runs(energy > max(a * e_noise, tf.MIN_ENERGY), ITEM_GAP)
            if abs(len(r) - n_items) < abs(len(best) - n_items):
                best = r
            if len(r) == n_items:
                break
            lo, hi = (a, hi) if len(r) > n_items else (lo, a)
        if len(best) != n_items:
            note = f"forced from {len(best)} to {n_items} items - listen to the flagged clips"
            best = force_count(best, energy, n_items)
        runs = best
    if not runs:
        raise ValueError("No speech found - check ALPHA or recording.")
    return runs, note


# ---------- features (identical to tone_features.extract, after segment) ----------
def features(seg, t0, t1, f0_avg):
    f0, vprob = tf.pitch(seg)
    st = 12 * np.log2(f0 / f0_avg)
    t_norm = np.linspace(0, 1, len(st))
    h12 = tf.h1_h2(seg, f0)
    hn = tf.hnr(seg)
    unvoiced = np.isnan(f0)
    voiced_st = st[~unvoiced]
    return {
        "duration_ms": round((t1 - t0) * 1000),
        "contour_semitones_10pt": tf.resample_contour(st),
        "start_st": float(np.round(voiced_st[0], 2)) if voiced_st.size else None,
        "end_st": float(np.round(voiced_st[-1], 2)) if voiced_st.size else None,
        "min_st": float(np.round(np.nanmin(st), 2)) if voiced_st.size else None,
        "max_st": float(np.round(np.nanmax(st), 2)) if voiced_st.size else None,
        "min_position": float(np.round(t_norm[np.nanargmin(st)], 2)) if voiced_st.size else None,
        "unvoiced_fraction": float(np.round(unvoiced.mean(), 2)),
        "unvoiced_mid_syllable": bool(unvoiced[len(st) // 4: 3 * len(st) // 4].any()),
        "mean_h1_h2_db": float(np.round(np.nanmean(h12), 2)),
        "mean_hnr_db": float(np.round(np.nanmean(hn), 2)),
    }


def syllable_segments(clip_path, n_syll):
    """Methodology segmentation (60 ms gap merge) on a phrase clip, adjusted to n_syll."""
    y = tf.load(clip_path)
    energy = frame_energy(y)
    speech = energy > max(tf.ALPHA * noise_floor(energy), tf.MIN_ENERGY)
    runs = find_runs(speech, tf.MAX_GAP)
    note = None
    if len(runs) != n_syll:
        note = f"energy found {len(runs)} syllable(s), adjusted to {n_syll}"
        runs = force_count(runs, energy, n_syll)
    segs = [(y[s * tf.HOP:e * tf.HOP + tf.WIN], s * tf.HOP / tf.SR, (e * tf.HOP + tf.WIN) / tf.SR)
            for s, e in runs]
    return segs, note


# ---------- text ----------
def norm_text(t):
    t = unicodedata.normalize("NFC", t).lower()
    return re.sub(r"[^\w\s]", "", t).strip()


def clean(o):
    """NaN -> None so the JSON is valid."""
    if isinstance(o, float) and math.isnan(o):
        return None
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, list):
        return [clean(v) for v in o]
    return o


# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", help="folder with this speaker's recordings (one file per round)")
    ap.add_argument("--out", required=True, help="output folder (keep outside the git repo)")
    ap.add_argument("--items", type=int, default=N_ITEMS, help="items per round (0 = no forcing)")
    a = ap.parse_args()

    src = Path(a.folder)
    out = Path(a.out)
    rounds = sorted(p for p in src.iterdir() if p.suffix.lower() in AUDIO_EXTS)
    if not rounds:
        sys.exit(f"No recordings in {src}")
    out.mkdir(parents=True, exist_ok=True)

    # ---- pass 1: split, save clips, transcribe ----
    items = []
    for r_i, rec in enumerate(rounds, 1):
        print(f"\n=== round {r_i}: {rec.name} ===")
        y = tf.load(str(rec))
        runs, note = split_items(y, a.items)
        if note:
            print(note)
        texts = None
        txt = rec.with_suffix(".txt")
        if txt.is_file():
            texts = [l.strip() for l in txt.read_text(encoding="utf-8").splitlines() if l.strip()]
            if len(texts) != len(runs):
                print(f"warning: {txt.name} has {len(texts)} lines but {len(runs)} items were found")
        clip_dir = out / "clips" / rec.stem
        clip_dir.mkdir(parents=True, exist_ok=True)
        n_lead = int(tf.NOISE_MS / 1000 * tf.SR)
        pad = int(PAD_S * tf.SR)
        for k, (s, e) in enumerate(runs, 1):
            a0, b0 = s * tf.HOP, min(e * tf.HOP + tf.WIN, len(y))
            clip = np.concatenate((y[:n_lead], y[max(0, a0 - pad):min(len(y), b0 + pad)]))
            path = clip_dir / f"{rec.stem}_{k:03d}.wav"
            sf.write(path, clip, tf.SR, subtype="FLOAT")
            asr = analyse(str(path))
            text = texts[k - 1] if texts and k <= len(texts) else asr["text"]
            items.append({"round": r_i, "recording": rec.name, "index": k, "clip": str(path),
                          "start_s": round(a0 / tf.SR, 3), "end_s": round(b0 / tf.SR, 3),
                          "text": text, "asr_text": asr["text"],
                          "asr_mean_confidence": asr["mean_confidence"],
                          "n_syllables": max(1, len(norm_text(text).split()))})
            print(f"{k:03d}  {a0 / tf.SR:7.2f}-{b0 / tf.SR:7.2f}s  {text}")

    # ---- speaker F0 average (Eq 12-13) ----
    calib = [it["clip"] for it in items if norm_text(it["text"]) in CALIB]
    found = sorted({norm_text(it["text"]) for it in items if norm_text(it["text"]) in CALIB})
    if len(found) == len(CALIB):
        f0_avg, f0_note = tf.speaker_f0_avg(calib), f"calibration items ({len(calib)} clips)"
    else:
        singles = [it["clip"] for it in items if it["n_syllables"] == 1]
        f0_avg = tf.speaker_f0_avg(singles)
        f0_note = (f"only {len(found)}/12 calibration items found - used all "
                   f"{len(singles)} single-syllable clips instead (deviates from Eq 13)")
    print(f"\nF0 average {f0_avg:.1f} Hz - {f0_note}")

    # ---- pass 2: features ----
    for it in items:
        if it["n_syllables"] == 1:
            it["unit"] = "word"
            it["features"] = tf.extract(it["clip"], f0_avg)       # exactly the learner path
        else:
            it["unit"] = "phrase"
            segs, note = syllable_segments(it["clip"], it["n_syllables"])
            sylls = norm_text(it["text"]).split()
            it["syllables"] = [dict(syllable=sylls[i] if i < len(sylls) else None,
                                    start_s=round(t0, 3), end_s=round(t1, 3),
                                    **features(seg, t0, t1, f0_avg))
                               for i, (seg, t0, t1) in enumerate(segs)]
            if note:
                it["segmentation_note"] = note

    per_round = {"f0_avg_hz": round(f0_avg, 1), "f0_avg_source": f0_note, "items": items}
    (out / "reference_items.json").write_text(
        json.dumps(clean(per_round), ensure_ascii=False, indent=2), encoding="utf-8")

    # ---- group takes across rounds ----
    groups = defaultdict(list)
    for it in items:
        groups[norm_text(it["text"])].append(it)
    ref = []
    for text, takes in groups.items():
        entry = {"text": text, "unit": takes[0]["unit"], "n_takes": len(takes),
                 "takes": [{"round": t["round"], "index": t["index"]} for t in takes]}
        if takes[0]["unit"] == "word":
            c = [t["features"]["contour_semitones_10pt"] for t in takes]
        else:
            c = [sum((s["contour_semitones_10pt"] for s in t["syllables"]), []) for t in takes]
        c = np.array([[np.nan if v is None else v for v in row] for row in c
                      if len(row) == len(c[0])], dtype=float)
        if c.size:
            entry["mean_contour_semitones"] = np.round(np.nanmean(c, axis=0), 2).tolist()
            entry["sd_contour_semitones"] = np.round(np.nanstd(c, axis=0), 2).tolist()
        ref.append(entry)
    (out / "reference_set.json").write_text(
        json.dumps(clean({"f0_avg_hz": round(f0_avg, 1), "items": ref}), ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(f"\n{len(items)} clips, {len(ref)} distinct items -> {out}")


if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore", category=RuntimeWarning)   # all-NaN means on silent frames
    main()
