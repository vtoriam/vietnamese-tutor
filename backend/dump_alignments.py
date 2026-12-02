"""One-off: run the aligner on every multi-word reference phrase and save the raw word times to
vietnam/models/align_dump.json, so the boundary rule can be tuned without re-running the model.

    cd backend && source .venv/bin/activate && python3 dump_alignments.py
"""
import csv
import json
import sys
from pathlib import Path

from align import ALIGN_MODEL_DIR, align_words
from tone_features import syllables_from_text

HERE = Path(__file__).resolve().parent
CLIPS = HERE / "../../reference-clips"
out, failed = {}, []
with open(HERE / "../../phrases.csv", encoding="utf-8") as f:
    phrases = [(int(r["num"]), r["text"]) for r in csv.DictReader(f)]
for num, text in phrases:
    words = syllables_from_text(text)
    if len(words) < 2:
        continue
    for rnd in ("round1", "round2", "round3"):
        clip = CLIPS / rnd / f"{num:03d}.wav"
        if not clip.exists():
            continue
        try:
            out[f"{rnd}/{num:03d}"] = align_words(clip, words)
        except Exception as exc:
            failed.append(f"{rnd}/{num:03d}: {exc}")
    print(f"{num:03d} {text}", flush=True)
dest = ALIGN_MODEL_DIR.parent / "align_dump.json"
dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"saved {len(out)} alignments to {dest}; failed: {failed or 'none'}")
