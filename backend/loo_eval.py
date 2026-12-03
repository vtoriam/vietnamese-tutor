"""
Leave-one-out check on the native speaker's own takes: how often a correct native syllable is
wrongly marked "differs" (lower is better), and how often it is "not measurable".

For every phrase with 3 usable takes, each take in turn plays the learner and the other two
build the reference (same formula as compile_reference.py). Uses compare.py's real verdict code.

    python3 loo_eval.py reference_align
"""
import json
import sys
from pathlib import Path

import compare as cmp
import compile_reference as cr

ref_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "reference_align")
final = {p["num"]: p for p in json.loads((ref_dir / "reference_final.json").read_text())["phrases"]}
sets = json.loads((ref_dir / "reference_set.json").read_text())["phrases"]

syl_n = syl_bad = syl_unclear = ph_n = ph_bad = 0
bad_by_tone = {}
for p in sets:
    num = int(p["num"])
    used = final.get(num, {}).get("takes_used", [])
    if len(used) < 3:
        continue
    words = cmp.tf.syllables_from_text(p["text"])
    for held in used:
        others = [r for r in used if r != held]
        ref_syll = [cr.summarise(w, {r: p["takes"][r]["syllables"][i] for r in others},
                                 {r: 0.0 for r in others}) for i, w in enumerate(words)]
        mine = [dict(s) for s in p["takes"][held]["syllables"]]
        cmp.tf.extract = lambda *a, _m=mine, **k: [dict(s) for s in _m]
        res = cmp.compare("x.wav", p["text"], 100.0,
                          {cmp._key(p["text"]): {"num": num, "syllables": ref_syll}})
        ph_n += 1
        bad = 0
        for s in res["syllables"]:
            syl_n += 1
            if s["result"] == "differs":
                bad += 1
                bad_by_tone[s["expected_tone"]] = bad_by_tone.get(s["expected_tone"], 0) + 1
            elif s["result"] == "not measurable":
                syl_unclear += 1
        syl_bad += bad
        ph_bad += bad > 0

print(f"{ref_dir}: native syllables wrongly 'differs' {syl_bad}/{syl_n} = {100*syl_bad/syl_n:.1f}%  "
      f"phrases {ph_bad}/{ph_n} = {100*ph_bad/ph_n:.1f}%  unclear {syl_unclear} ({100*syl_unclear/syl_n:.1f}%)")
print("  wrong by tone:", dict(sorted(bad_by_tone.items())))
