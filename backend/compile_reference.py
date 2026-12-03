"""
Compile the final reference data from build_reference.py's per-clip output.

Run build_reference.py first, then:
    python3 compile_reference.py

Reads (defaults relative to this file):
  reference/round<N>/<num>.json     per-clip features from build_reference.py
  ../../reference-clips/round<N>/   the clips (to measure each take's background noise)
  ../../phrases.csv                 num, text, syllables
  exclude.txt (optional)            takes to leave out by hand, one per line:
                                        round2/073  bad syllable split

Writes reference/reference_final.json: per phrase and syllable, the native speaker's mean
contour with a tolerance band, duration, dip position, voicing break and HNR,
plus which takes were used or excluded and why.

Rules:
  - Background noise of a take = energy of the 0.5 s of silence before the
    phrase, in dB relative to round 1 (the cleanest round, its median take).
    Takes more than NOISE_LIMIT_DB noisier are left out of all averages.
  - HNR is averaged only over takes within HNR_NOISE_LIMIT_DB (noise lowers HNR).
  - Tolerance per contour point = max(TOL_SD_MULT x SD, TOL_FLOOR_ST): three
    takes give a rough SD, so the floor stops the band being impossibly narrow.
  - H1-H2 is not carried over (unreliable without formant correction); it stays
    in the per-clip files.
"""
import argparse
import csv
import datetime
import json
import unicodedata
from pathlib import Path

import numpy as np
import soundfile as sf

import tone_features as tf

HERE = Path(__file__).resolve().parent

# ---- settings (report these in the methodology) ----
NOISE_LIMIT_DB = 6.0        # leave a take out if its background noise is this much above round 1
HNR_NOISE_LIMIT_DB = 4.0    # average HNR only over takes at most this much above round 1
TOL_SD_MULT = 2.0           # tolerance = 2 x SD across takes ...
TOL_FLOOR_ST = 1.5          # ... but never narrower than this (semitones)
LEAD_S = 0.5                # silence at the start of every clip

TONES = {"́": "sắc", "̀": "huyền", "̉": "hỏi", "̃": "ngã", "̣": "nặng"}


def tone_of(syllable):
    """Tone name from the diacritic (no mark = ngang)."""
    for ch in unicodedata.normalize("NFD", syllable):
        if ch in TONES:
            return TONES[ch]
    return "ngang"


def lead_noise_db(path):
    """Median 20 ms frame power of the clip's leading 0.5 s, in dB."""
    x, fs = sf.read(str(path), dtype="float64")
    if x.ndim > 1:
        x = x.mean(axis=1)
    lead = x[: int(LEAD_S * fs)]
    win, hop = int(0.02 * fs), int(0.01 * fs)
    p = [np.mean(lead[i:i + win] ** 2) for i in range(0, len(lead) - win + 1, hop)]
    return 10 * np.log10(np.median(p) + 1e-20)


def nan_list(values, nd=2):
    return [None if v is None or np.isnan(v) else round(float(v), nd) for v in values]


def summarise(word, takes, noise):
    """One syllable across the takes used. takes: {round: syllable dict}."""
    c = np.array([[np.nan if v is None else v for v in t["contour_semitones_10pt"]]
                  for t in takes.values()], dtype=float)
    with np.errstate(all="ignore"):
        mean, sd = np.nanmean(c, axis=0), np.nanstd(c, axis=0)
    tol = np.where(np.isnan(sd), np.nan, np.maximum(TOL_SD_MULT * sd, TOL_FLOOR_ST))
    durs = [t["duration_ms"] for t in takes.values()]
    mins = [t["min_position"] for t in takes.values() if t["min_position"] is not None]
    hnr = [t["mean_hnr_db"] for r, t in takes.items()
           if t["mean_hnr_db"] is not None and noise[r] <= HNR_NOISE_LIMIT_DB]
    breaks = sum(bool(t["unvoiced_mid_syllable"]) for t in takes.values())
    return {
        "syllable": word,
        "tone": tone_of(word),
        "contour_mean": nan_list(mean),
        "contour_tolerance": nan_list(tol),
        "duration_ms_mean": round(float(np.mean(durs))),
        "duration_ms_range": [min(durs), max(durs)],
        "min_position_mean": round(float(np.mean(mins)), 2) if mins else None,
        "voicing_break": f"{breaks}/{len(takes)}",
        "hnr_db_mean": round(float(np.mean(hnr)), 2) if hnr else None,
        "hnr_takes": len(hnr),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default=HERE / "reference", type=Path, help="build_reference.py output")
    ap.add_argument("--clips", default=HERE / "../../reference-clips", type=Path)
    ap.add_argument("--phrases", default=HERE / "../../phrases.csv", type=Path)
    ap.add_argument("--exclude", default=HERE / "exclude.txt", type=Path)
    ap.add_argument("--out", default=None, type=Path, help="default: <ref>/reference_final.json")
    a = ap.parse_args()
    out = a.out or a.ref / "reference_final.json"
    tf.segmenter_for_reference(a.ref)      # label the reference with the method its folder was built with

    with open(a.phrases, encoding="utf-8") as f:
        phrases = [dict(num=int(r["num"]), text=r["text"]) for r in csv.DictReader(f)]
    rounds = sorted(p.name for p in a.ref.iterdir() if p.is_dir() and p.name.startswith("round"))
    if not rounds:
        raise SystemExit(f"No round folders in {a.ref} - run build_reference.py first")

    manual = {}
    if a.exclude.is_file():
        for line in a.exclude.read_text(encoding="utf-8").splitlines():
            line = line.split("#")[0].strip()
            if line:
                take, _, why = line.partition(" ")
                manual[take.removesuffix(".wav")] = why.strip() or "excluded by hand"

    # ---- background noise of every take, relative to round 1 ----
    raw_db = {(r, ph["num"]): lead_noise_db(a.clips / r / f"{ph['num']:03d}.wav")
              for r in rounds for ph in phrases
              if (a.clips / r / f"{ph['num']:03d}.wav").is_file()}
    base = float(np.median([v for (r, _), v in raw_db.items() if r == rounds[0]]))
    rel = {k: v - base for k, v in raw_db.items()}

    f0 = None
    final, excluded_all, thin = [], [], []
    for ph in phrases:
        n = ph["num"]
        used, noise, excluded = {}, {}, []
        for r in rounds:
            jf = a.ref / r / f"{n:03d}.json"
            if not jf.is_file() or (r, n) not in rel:
                excluded.append({"take": r, "reason": "missing"})
                continue
            d = json.loads(jf.read_text(encoding="utf-8"))
            f0 = f0 or d.get("f0_avg_hz")
            noise[r] = round(rel[(r, n)], 1)
            key = f"{r}/{n:03d}"
            if key in manual:
                excluded.append({"take": r, "reason": manual[key]})
            elif noise[r] > NOISE_LIMIT_DB:
                excluded.append({"take": r, "reason": f"background noise +{noise[r]} dB"})
            else:
                used[r] = d["syllables"]
        excluded_all += [f"{n:03d} {e['take']}: {e['reason']}" for e in excluded]
        entry = {"num": n, "text": ph["text"], "takes_used": list(used),
                 "takes_excluded": excluded, "noise_db_vs_round1": noise, "syllables": []}
        if used:
            words = [s["syllable"] for s in next(iter(used.values()))]
            for i, w in enumerate(words):
                entry["syllables"].append(
                    summarise(w, {r: s[i] for r, s in used.items()}, noise))
        if len(used) < 2:
            thin.append(f"{n:03d} ({len(used)} take)")
        final.append(entry)

    meta = {
        "speaker_f0_avg_hz": f0,
        "rounds": rounds,
        "built": datetime.date.today().isoformat(),
        "settings": {"noise_limit_db": NOISE_LIMIT_DB, "hnr_noise_limit_db": HNR_NOISE_LIMIT_DB,
                     "tolerance": f"max({TOL_SD_MULT} x SD, {TOL_FLOOR_ST} st)",
                     "noise_baseline": f"median lead noise of {rounds[0]} clips",
                     # how the clips were cut and pitch-tracked; the app checks these match before
                     # using this reference with the phrase aligner
                     "segmenter": tf.SEGMENT_METHOD if tf.segmenter_in_use() == "align" else "energy",
                     "pitch_resolution": tf.PITCH_RESOLUTION},
        "contour_units": "semitones re speaker F0 average, 10 time-normalised points",
    }
    out.write_text(json.dumps({**meta, "phrases": final}, ensure_ascii=False, indent=2),
                   encoding="utf-8")

    print(f"{len(final)} phrases -> {out}")
    print(f"{len(excluded_all)} takes excluded:")
    for e in excluded_all:
        print("  " + e)
    if thin:
        print("phrases with fewer than 2 takes left: " + ", ".join(thin))


if __name__ == "__main__":
    main()
