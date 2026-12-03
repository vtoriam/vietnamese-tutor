"""
Build the native-speaker reference set from the split clips.

Every clip goes through tone_features.extract() - exactly the same code path as
learner audio - so reference and learner features are directly comparable.

Inputs (defaults are relative to this file):
  ../../reference-clips/round<N>/001..100.wav   clips from split_100.m
  ../../phrases.csv                             num, text, syllables

Outputs (in --out, default backend/reference/):
  round<N>/<num>.json      one per clip, same format as the tone_features.py CLI
  reference_set.json       all phrases: every take + per-syllable mean/SD contour
                           across rounds (the native speaker's natural range, for comparison)
  check_report.txt         everything that needs a listen (also printed at the end)

Checks: missing clips, analysis errors, estimated syllable boundaries, non-silent
lead, implausible syllable durations, syllables with little pitch, one take much
longer/shorter than the other rounds (wrong clip?), rounds disagreeing on a contour.

Speaker F0 average (Eq 12-13): the minimal tone sets (phrases 34-51: ma/ta/la x six
tones) from every round.

Usage:
  python3 build_reference.py
  python3 build_reference.py --clips <folder> --out <folder>
"""
import argparse
import contextlib
import csv
import io
import json
from pathlib import Path

import numpy as np

import tone_features as tf

HERE = Path(__file__).resolve().parent
CALIB_NUMS = range(34, 52)          # ma/ta/la x six tones

# ---- sanity-check thresholds (anything outside goes on the "to check" list) ----
MAX_SD_ST = 3.0                     # rounds disagree: contour SD across rounds (semitones)
SYLL_MS = (60, 800)                 # plausible syllable duration range
TAKE_RATIO = 1.8                    # a take this many times longer/shorter than the others
MIN_VOICED_PTS = 5                  # contour points with a pitch value (of 10)


def run_clip(path, f0_avg, words):
    """tone_features.extract() on one clip; returns (syllables, warnings, error)."""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stderr(buf):
            sylls = tf.extract(str(path), f0_avg, words=words)
        error = None
    except Exception as e:                      # keep going; report at the end
        sylls, error = None, f"{type(e).__name__}: {e}"
    warns = [l.strip() for l in buf.getvalue().splitlines() if l.startswith("warning")]
    return sylls, warns, error


def mean_sd(takes, n_syll):
    """Per-syllable mean and SD of the 10-point contour across takes (None -> NaN)."""
    out = []
    for i in range(n_syll):
        rows = [[np.nan if v is None else v for v in t[i]["contour_semitones_10pt"]]
                for t in takes]
        c = np.array(rows, dtype=float)
        with np.errstate(all="ignore"):
            m, s = np.nanmean(c, axis=0), np.nanstd(c, axis=0)
        out.append({
            "mean_contour_semitones_10pt": [None if np.isnan(v) else round(float(v), 2) for v in m],
            "sd_contour_semitones_10pt": [None if np.isnan(v) else round(float(v), 2) for v in s],
            "mean_duration_ms": round(float(np.mean([t[i]["duration_ms"] for t in takes]))),
        })
    return out


def check_phrase(entry):
    """Plain sanity checks on one phrase's takes. Returns a list of messages."""
    msgs, takes = [], entry["takes"]
    for rname, t in takes.items():
        for word, syl in zip(entry["syllables"], t["syllables"]):
            if not SYLL_MS[0] <= syl["duration_ms"] <= SYLL_MS[1]:
                msgs.append(f"{rname}: '{word}' lasts {syl['duration_ms']} ms (bad cut?)")
            voiced = sum(v is not None for v in syl["contour_semitones_10pt"])
            if voiced < MIN_VOICED_PTS:
                msgs.append(f"{rname}: '{word}' has pitch at only {voiced}/10 points")
    # one take much longer/shorter than the rest -> mislabelled clip or bad split
    if len(takes) >= 2:
        total = {r: sum(s["duration_ms"] for s in t["syllables"]) for r, t in takes.items()}
        med = float(np.median(list(total.values())))
        for r, d in total.items():
            if med and not (1 / TAKE_RATIO <= d / med <= TAKE_RATIO):
                msgs.append(f"{r}: phrase lasts {d} ms vs {med:.0f} ms in the other rounds "
                            f"(wrong clip?)")
    # rounds disagree on the contour shape
    for word, agg in zip(entry["syllables"], entry.get("across_rounds", [])):
        sd = [v for v in agg["sd_contour_semitones_10pt"] if v is not None]
        if len(takes) >= 2 and sd and max(sd) > MAX_SD_ST:
            msgs.append(f"rounds disagree on '{word}' (contour SD up to {max(sd):.1f} st)")
    return msgs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clips", default=HERE / "../../reference-clips", type=Path)
    ap.add_argument("--phrases", default=HERE / "../../phrases.csv", type=Path)
    ap.add_argument("--out", default=HERE / "reference", type=Path)
    a = ap.parse_args()

    # A reference built for the aligner must really be cut by the aligner. If its model or
    # libraries can't load, stop here instead of quietly falling back to energy dips and
    # writing a reference that claims to be aligned.
    if tf.segmenter_for_reference(a.out) == "align":
        try:
            from align import warm_up
            warm_up()
        except Exception as exc:
            raise SystemExit(f"The aligner can't load ({exc}). Activate the venv "
                             "(source .venv/bin/activate) or pip install -r requirements.txt, "
                             "then run this again.")

    with open(a.phrases, encoding="utf-8") as f:
        phrases = [dict(num=int(r["num"]), text=r["text"]) for r in csv.DictReader(f)]
    rounds = sorted(p for p in a.clips.iterdir() if p.is_dir() and p.name.startswith("round"))
    if not rounds:
        raise SystemExit(f"No round folders in {a.clips}")
    print(f"{len(phrases)} phrases x {len(rounds)} rounds ({', '.join(r.name for r in rounds)})")

    # ---- speaker F0 average ----
    calib = [r / f"{n:03d}.wav" for r in rounds for n in CALIB_NUMS if (r / f"{n:03d}.wav").is_file()]
    f0_avg = tf.speaker_f0_avg([str(p) for p in calib])
    print(f"speaker F0 average {f0_avg:.1f} Hz from {len(calib)} calibration clips\n")

    # ---- features for every clip ----
    problems, ref = [], []
    for ph in phrases:
        words = tf.syllables_from_text(ph["text"])
        entry = {"num": ph["num"], "text": ph["text"], "syllables": words, "takes": {}}
        for r in rounds:
            clip = r / f"{ph['num']:03d}.wav"
            if not clip.is_file():
                problems.append(f"{r.name}/{clip.name}: missing")
                continue
            sylls, warns, error = run_clip(clip, f0_avg, words)
            tag = f"{r.name}/{clip.name}"
            if error:
                problems.append(f"{tag}: {error}")
                continue
            for w in warns:
                problems.append(f"{tag}: {w}")
            entry["takes"][r.name] = {"syllables": sylls, "warnings": warns}
            out_dir = a.out / r.name
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / f"{ph['num']:03d}.json").write_text(json.dumps(
                {"f0_avg_hz": round(f0_avg, 1), "text": ph["text"], "syllables": sylls},
                ensure_ascii=False, indent=2), encoding="utf-8")
        takes = [t["syllables"] for t in entry["takes"].values()]
        if takes:
            entry["across_rounds"] = mean_sd(takes, len(words))
        checks = check_phrase(entry)
        entry["checks"] = checks
        problems += [f"{ph['num']:03d}: {m}" for m in checks]
        ref.append(entry)
        print(f"{ph['num']:03d}  {len(entry['takes'])} take(s)  {ph['text']}")

    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "reference_set.json").write_text(json.dumps(
        {"speaker_f0_avg_hz": round(f0_avg, 1), "calibration_clips": len(calib),
         "rounds": [r.name for r in rounds], "phrases": ref},
        ensure_ascii=False, indent=2), encoding="utf-8")

    n_ok = sum(len(e["takes"]) for e in ref)
    print(f"\n{n_ok} clips analysed -> {a.out}")
    report = a.out / "check_report.txt"
    report.write_text("\n".join(problems) + "\n" if problems else "all checks passed\n",
                      encoding="utf-8")
    if problems:
        print(f"{len(problems)} to check (also saved to {report.name}):")
        for p in problems:
            print("  " + p)
    else:
        print("all checks passed")


if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore", category=RuntimeWarning)   # all-NaN means on silent frames
    main()
