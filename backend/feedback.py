"""Turn a PhoWhisper transcript into structured LLM feedback.

Pipeline: audio -> transcribe.analyse -> find_differences (plain code) -> LLM explains.

Usage:
    export ANTHROPIC_API_KEY=...     # keep the key on the backend only
    python feedback.py audio.wav --target "phở" --meaning "pho (noodle soup)"

Needs: pip install anthropic   (plus what transcribe.py needs)
NOT TESTED against the real API. Check parameter names in the Anthropic docs.
"""
import argparse
import json
import os
import unicodedata
from pathlib import Path

from dotenv import load_dotenv
from sound_hints import missing_word_hint, sound_hints

load_dotenv(Path(__file__).with_name(".env"))

# Which Claude model writes the feedback. Choose when starting the backend, e.g.
#   LLM_MODEL=claude-haiku-5-5 uvicorn api:app --port 8000     (fastest - good for demos)
#   LLM_MODEL=claude-sonnet-5-5 ...                             (default)
#   LLM_MODEL=claude-opus-5-5 ...                               (strongest, slowest)
LLM_MODEL = os.getenv("LLM_MODEL", "claude-sonnet-5-5")
LLM_MODELS = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"]   # choosable per session (dev)
EFFORT = "low"                    # low / medium / high / xhigh / max; choose in the pilot
MAX_ITEMS = 2                    # long phrases: only the biggest problems, short feedback
MAX_OUTPUT_TOKENS = 2000          # thinking counts toward this, so leave room for it

# Combining marks that carry the six Vietnamese tones (ngang has no mark).
TONE_MARKS = {"\u0300": "huyền", "\u0301": "sắc", "\u0309": "hỏi", "\u0303": "ngã", "\u0323": "nặng"}
CATEGORIES = ["tone", "initial_consonant", "final_consonant", "other"]

SYSTEM_PROMPT = """You are a pronunciation tutor for English-speaking learners of Vietnamese (Northern dialect).
You explain differences that have ALREADY been detected. You do not decide whether a difference exists.
Rules:
- Use only the fields in the input. Never say you heard the audio. Never describe sounds the input does not describe.
- The transcript comes from a speech recogniser and may be wrong. Write "the recogniser heard..." or "the transcript suggests...", not "you said...".
- Northern dialect: d, gi and r sound the same, as do s and x, and ch and tr. A spelling difference between them is NOT an error. Never tell the learner to change one into another.
- Each detected difference lists expected_parts, heard_parts and differing_parts (initial, vowel, final, tone). Explain only the parts in differing_parts. You may say the other parts matched.
- A difference with source "acoustic" or acoustic_evidence is backed by pitch-contour analysis. Treat that evidence as authoritative for tone; do not infer a tone error from the transcript when acoustic evidence says it matched.
- acoustic_backed_parts lists the parts supported acoustically; contour evidence supports tone only.
- For acoustic evidence, explain only what the supplied contour evidence supports. Do not claim the recogniser heard a specific tone.
- Cover tones, vowels, initial consonants and final consonants only. No grammar or vocabulary comments.
- Write in English. Use Vietnamese only for the target word and examples.
- summary: one or two plain, encouraging sentences. No score or percentage.
- Each item: explanation (1-2 sentences, why it matters) and tip (one concrete action).
- Keep it short. Report at most {max_items} items (the biggest problems first) and never more than three
  sentences in the summary. List a word only if something about it was wrong; do not walk through the
  words that were fine. In a long phrase, mention the rest in one short sentence at most.
- If detected_differences is empty, return an empty items list and a short summary saying no issues were found.
- recogniser_confidence is how sure the speech recogniser was. It is not a pronunciation score.
Plain language (the learner has no linguistics or audio background):
- Never use technical words: contour, pitch range, semitones, milliseconds, ms, voicing, native takes, recogniser confidence, initial, final, onset, rime.
  Say "the first sound", "the vowel", "the ending sound", "your voice went up/down", "a bit long/short" instead. Say "the app heard", not "the recogniser".
- acoustic_evidence is already in plain words: what_the_learner_did, what_the_tone_should_do, part_by_part and practice_steps.
  Build the explanation from what_the_learner_did vs what_the_tone_should_do and the part_by_part notes that are not "good". Mention what was good too.
  Build the tip from practice_steps (you may shorten them). Never add numbers.
  If acoustic_evidence has key_point, it is the most important thing: lead the explanation with it
  and make the summary mention it plainly. Don't call it "a small tweak".
- Be warm and encouraging. Learners should come away knowing exactly what to try next.
- Every acoustic difference is a tone the pitch check marked as NOT matching the native speaker. Never
  say or imply that such a tone was right, "rose the way it should", or "matched" - even if
  what_the_learner_did sounds similar to what_the_tone_should_do; explain what differed instead.
  Only praise tones that are not in detected_differences.
Sounds:
- A difference may include sound_hints with likely_cause and how_to_fix for each part that differed.
  These come from known patterns for English speakers and are reliable: base the explanation on likely_cause
  and the tip on how_to_fix (you may reword slightly, keep the concrete instruction). Do not invent other causes.
Native audio:
- play_native_audio: true if listening to the native speaker would help the learner fix something
  (a tone, vowel or consonant to copy, or a word the app couldn't hear clearly). false if nothing needs
  fixing. Only tell the learner to listen to the native audio when play_native_audio is true.
- If a difference has heard_certainty "unsure", the app was not sure what it heard. Say it "might" have
  sounded like that, keep it gentle, and suggest listening to the native audio.
- If the transcript matched the target and there are no differences, say clearly what went well.
- If a difference has unclear_word true, the app could not make that word out. Do not list or guess
  which sounds were wrong and do not repeat what was heard: say the app couldn't hear that word clearly,
  and suggest saying it again slowly and clearly after listening to the native audio. Set heard to null.
  A tone backed by acoustic_evidence on that word is still real: explain it as usual.
Return JSON only.""".replace("{max_items}", str(MAX_ITEMS))

FEEDBACK_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "play_native_audio": {"type": "boolean"},
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "word_index": {"type": "integer"},
                    "expected": {"type": "string"},
                    "heard": {"anyOf": [{"type": "string"}, {"type": "null"}]},
                    "category": {"type": "string", "enum": CATEGORIES},
                    "explanation": {"type": "string"},
                    "tip": {"type": "string"},
                },
                "required": ["word_index", "expected", "heard", "category", "explanation", "tip"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["summary", "play_native_audio", "items"],
    "additionalProperties": False,
}


# Northern dialect: letters in the same group sound the same, so a spelling difference is not an error.
INITIAL_SOUND = {"d": "z", "gi": "z", "r": "z", "s": "s", "x": "s", "ch": "c", "tr": "c",
                 "c": "k", "k": "k", "g": "gh", "gh": "gh", "ng": "ng", "ngh": "ng"}
INITIALS = ["ngh", "ng", "nh", "ph", "th", "tr", "ch", "kh", "gh", "gi", "qu",
            "b", "c", "d", "đ", "g", "h", "k", "l", "m", "n", "p", "r", "s", "t", "v", "x"]
VOWELS = "aăâeêioôơuưy"
FINALS = ["ng", "nh", "ch", "c", "m", "n", "p", "t"]
PART_CATEGORY = {"initial": "initial_consonant", "vowel": "vowel", "final": "final_consonant", "tone": "tone"}


def split_tone(syllable):
    """Return (letters without the tone mark, tone name). Vowel marks like ơ or ă are kept."""
    tone, base = "ngang", []
    for ch in unicodedata.normalize("NFD", syllable.lower()):
        if ch in TONE_MARKS:
            tone = TONE_MARKS[ch]
        else:
            base.append(ch)
    return unicodedata.normalize("NFC", "".join(base)), tone


def parse_syllable(syllable):
    """Split a syllable into initial, vowel, final and tone."""
    base, tone = split_tone(syllable)
    initial = next((i for i in INITIALS if base.startswith(i)), "")
    rest = base[len(initial):]
    if initial == "gi" and (not rest or rest[0] not in VOWELS):
        rest = "i" + rest  # in gi, gì, gin the i is also the vowel
    final = ""
    for f in FINALS:
        if rest.endswith(f) and len(rest) > len(f):
            final, rest = f, rest[: -len(f)]
            break
    vowel = "i" if rest == "y" else rest  # y and i are spelling variants
    return {"initial": initial, "vowel": vowel, "final": final, "tone": tone}


_PART_WEIGHT = {"initial": 0.3, "vowel": 0.35, "final": 0.2, "tone": 0.15}
GAP_COST = 0.7   # cost of a skipped or extra word; two gaps cost more than one complete mismatch


def _word_distance(expected, heard):
    """0 = same syllable (Northern-equivalent initials count as equal), 1 = nothing in common."""
    e, h = parse_syllable(expected), parse_syllable(heard)
    d = 0.0
    if INITIAL_SOUND.get(e["initial"], e["initial"]) != INITIAL_SOUND.get(h["initial"], h["initial"]):
        d += _PART_WEIGHT["initial"]
    for part in ("vowel", "final", "tone"):
        if e[part] != h[part]:
            d += _PART_WEIGHT[part]
    return d


def align_heard_words(expected_words, heard_words):
    """Pair each expected word with the heard word that best matches it, allowing for words the
    recogniser dropped or added (edit-distance alignment). Returns a heard index (or None) per expected
    word. Matching by position instead would shift every later word after one dropped word."""
    n, m = len(expected_words), len(heard_words)
    cost = [[0.0] * (m + 1) for _ in range(n + 1)]
    move = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        cost[i][0], move[i][0] = i * GAP_COST, "skip_expected"
    for j in range(1, m + 1):
        cost[0][j], move[0][j] = j * GAP_COST, "skip_heard"
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            options = [
                (cost[i - 1][j - 1] + _word_distance(expected_words[i - 1], heard_words[j - 1]), "pair"),
                (cost[i - 1][j] + GAP_COST, "skip_expected"),
                (cost[i][j - 1] + GAP_COST, "skip_heard"),
            ]
            cost[i][j], move[i][j] = min(options, key=lambda o: o[0])
    pairs, i, j = [None] * n, n, m
    while i > 0 or j > 0:
        step = move[i][j]
        if step == "pair":
            pairs[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif step == "skip_expected":
            i -= 1
        else:
            j -= 1
    return pairs


def find_differences(target, transcript):
    """Compare target and transcript word by word. Plain code, no LLM.

    Each word is split into initial, vowel, final and tone. Initials that sound
    the same in the Northern dialect (d, gi, r and so on) count as equal.
    Heard words are paired with target words by alignment (see align_heard_words), so a word the
    recogniser dropped or added only affects that word, not every word after it.
    """
    clean = lambda w: w.strip(".,!?;:\"' ")
    expected_words = [clean(w) for w in target.split()]   # "quá!" -> "quá"; keeps word positions
    heard_words = [clean(w) for w in transcript.split() if clean(w)]
    pairs = align_heard_words(expected_words, heard_words)
    diffs = []
    for i, exp in enumerate(expected_words):
        j = pairs[i]
        heard = heard_words[j] if j is not None else None
        if heard is None:
            diffs.append({"word_index": i, "expected": exp, "heard": None, "category": "other",
                          "heard_index": None, "sound_hints": missing_word_hint()})
            continue
        e, h = parse_syllable(exp), parse_syllable(heard)
        differing = []
        if INITIAL_SOUND.get(e["initial"], e["initial"]) != INITIAL_SOUND.get(h["initial"], h["initial"]):
            differing.append("initial")
        for part in ("vowel", "final", "tone"):
            if e[part] != h[part]:
                differing.append(part)
        if not differing:
            continue
        diff = {
            "word_index": i, "heard_index": j, "expected": exp, "heard": heard,
            "category": PART_CATEGORY[differing[0]] if len(differing) == 1 else "other",
            "differing_parts": differing,
            "expected_parts": e, "heard_parts": h,
        }
        hints = sound_hints(e, h, differing)
        if hints:
            diff["sound_hints"] = hints
        if "initial" not in differing and e["initial"] != h["initial"]:
            diff["note"] = f"initials {e['initial']!r} and {h['initial']!r} sound the same in the Northern dialect"
        diffs.append(diff)
    return diffs


def combine_differences(target, transcript, acoustic_result=None):
    """Combine transcript differences with acoustic tone judgments when measurable."""
    differences = find_differences(target, transcript)
    heard_words = [
        word.strip(".,!?;:\"' ")
        for word in transcript.split()
        if word.strip(".,!?;:\"' ")
    ]
    expected_words = [w.strip(".,!?;:\"' ") for w in target.split()]
    pairs = align_heard_words(expected_words, heard_words)
    acoustic_result = acoustic_result or {}
    verdicts = {
        item["word_index"]: item["result"]
        for item in acoustic_result.get("syllables", [])
    }

    combined = []
    for difference in differences:
        # Once the pitch check has looked at a word (whatever its verdict), the transcript's tone mark
        # is ignored: PhoWhisper's tone marks are unreliable for learners, and the pitch check is the
        # authority on tone. A real tone problem arrives below from acoustic_result instead.
        if difference["word_index"] in verdicts:
            parts = difference.get("differing_parts", [])
            if "tone" in parts:
                parts.remove("tone")
                difference["expected_parts"].pop("tone", None)
                difference["heard_parts"].pop("tone", None)
                if not parts:
                    continue
                difference["category"] = (
                    PART_CATEGORY.get(parts[0], "other") if len(parts) == 1 else "other"
                )
        if difference["category"] == "vowel":
            difference["category"] = "other"
        combined.append(difference)

    for acoustic in acoustic_result.get("detected_differences", []):
        index = acoustic["word_index"]
        existing = next((item for item in combined if item["word_index"] == index), None)
        if existing is None:
            combined.append({
                "word_index": index,
                "expected": acoustic["expected"],
                "heard": heard_words[pairs[index]] if index < len(pairs) and pairs[index] is not None else None,
                "heard_index": pairs[index] if index < len(pairs) else None,
                "category": "tone",
                "differing_parts": ["tone"],
                "expected_parts": {"tone": acoustic["expected_tone"]},
                "heard_parts": {"tone": None},
                "source": "acoustic",
                "acoustic_backed_parts": ["tone"],
                "acoustic_evidence": acoustic["evidence"],
            })
            continue

        parts = existing.setdefault("differing_parts", [])
        if "tone" not in parts:
            parts.append("tone")
            existing.setdefault("expected_parts", {})["tone"] = acoustic["expected_tone"]
            existing.setdefault("heard_parts", {})["tone"] = None
        existing["category"] = (
            PART_CATEGORY.get(parts[0], "other") if len(parts) == 1 else "other"
        )
        existing["source"] = "acoustic" if parts == ["tone"] else "mixed"
        existing["acoustic_backed_parts"] = ["tone"]
        existing["acoustic_evidence"] = acoustic["evidence"]

    return combined


# --- Recognition leniency ---------------------------------------------------------------------
# PhoWhisper often mishears short, clipped syllables (e.g. "đắt" -> "đạt", "đặt", "đậm") even when they
# were said correctly. These rules stop the transcript from turning those mishearings into feedback.
REPORT_MIN_CONFIDENCE = 0.6    # below this, a single-part difference is dropped (not just softened)
CONFUSABLE_CONFIDENCE = 0.85   # sounds PhoWhisper often swaps need at least this confidence to count

# Pairs PhoWhisper commonly swaps on learners' speech (and that are acoustically close).
CONFUSABLE = {
    "initial": [{"đ", "d"}, {"đ", "t"}, {"t", "th"}, {"b", "p"}, {"c", "g"}, {"k", "g"}, {"n", "l"},
                {"", "h"}, {"qu", "h"}, {"qu", "c"}, {"qu", "k"}],
    "vowel": [{"ă", "a"}, {"â", "ơ"}, {"ă", "â"}, {"o", "ô"}, {"u", "ô"}, {"u", "o"}, {"e", "ê"}, {"u", "ư"}, {"ơ", "o"},
              {"ia", "iê"}, {"ua", "uô"}, {"ưa", "ươ"}],
    "final": [{"t", "c"}, {"t", "p"}, {"c", "p"}, {"c", "ch"}, {"n", "ng"}, {"n", "nh"}, {"ng", "nh"},
              {"m", "n"}, {"t", "m"}, {"t", "n"}, {"c", "ng"}, {"p", "m"}, {"t", ""}, {"c", ""}, {"p", ""}],
}


def _confusable(part, expected, heard):
    return {expected or "", heard or ""} in CONFUSABLE.get(part, [])


def apply_recognition_leniency(differences, word_confidences):
    """Drop or downgrade transcript-based sound differences PhoWhisper can't be trusted on.

    word_confidences[i] is PhoWhisper's confidence in heard word i (None if unknown).
    - Tone parts backed by the pitch check are never touched.
    - A difference made only of commonly-swapped sounds needs high confidence (CONFUSABLE_CONFIDENCE).
    - A single-part difference PhoWhisper was unsure about (< REPORT_MIN_CONFIDENCE) is dropped.
    - Two or more parts with low confidence, or three or more parts at all, means the app couldn't make
      the word out: it becomes one "unclear word" item instead of a list of guessed mistakes.
    - Remaining low-ish confidence differences are marked unsure, so the feedback says "might".
    """
    kept = []
    for d in differences:
        j = d.get("heard_index", d["word_index"])
        conf = word_confidences[j] if j is not None and j < len(word_confidences) else None
        acoustic_parts = set(d.get("acoustic_backed_parts", []))
        sound_parts = [p for p in d.get("differing_parts", []) if p not in acoustic_parts]
        if not d.get("heard") or not sound_parts:      # missing word, or pitch-only difference
            kept.append(d)
            continue
        e, h = d.get("expected_parts", {}), d.get("heard_parts", {})
        real = [p for p in sound_parts if p == "tone" or not _confusable(p, e.get(p), h.get(p))
                or (conf is not None and conf >= CONFUSABLE_CONFIDENCE)]
        dropped = [p for p in sound_parts if p not in real]
        for p in dropped:                               # commonly misheard, not confident: drop it
            d["differing_parts"].remove(p)
            d.get("sound_hints", {}).pop(p, None)
        sound_parts = real
        if not d["differing_parts"]:
            continue
        unsure = conf is None or conf < REPORT_MIN_CONFIDENCE
        if sound_parts and ((unsure and len(sound_parts) >= 2) or len(sound_parts) >= 3):
            d["unclear_word"] = True
            d.pop("sound_hints", None)
        elif sound_parts and unsure and conf is not None:
            for p in sound_parts:                       # one unsure sound difference: drop it
                d["differing_parts"].remove(p)
                d.get("sound_hints", {}).pop(p, None)
            if not d["differing_parts"]:
                continue
        elif sound_parts and conf is not None and conf < CONFUSABLE_CONFIDENCE:
            d["heard_certainty"] = "unsure"
        parts = d["differing_parts"]
        d["category"] = PART_CATEGORY.get(parts[0], "other") if len(parts) == 1 else "other"
        if d["category"] == "vowel":
            d["category"] = "other"
        kept.append(d)
    return kept


def local_feedback(target, differences):
    """Feedback written by plain code, used when nothing was wrong (no need to wait for the LLM) or
    when the LLM call fails, so a recording is never lost to a network problem. Uses the same
    plain-English evidence and hints the LLM would have been given."""
    items = []
    for d in differences:
        ev = d.get("acoustic_evidence") or {}
        hints = d.get("sound_hints") or {}
        if d.get("unclear_word"):
            explanation = f"The app couldn't hear '{d['expected']}' clearly, so it can't say which sounds need work."
            tip = f"Listen to the native audio, then say '{d['expected']}' again slowly and clearly."
        elif ev:
            explanation = " ".join(x for x in (
                ev.get("key_point"),
                f"Your {ev['what_the_learner_did']}." if ev.get("what_the_learner_did") not in (None, "unclear") else None,
                f"{ev['what_the_tone_should_do'][0].upper()}{ev['what_the_tone_should_do'][1:]}." if ev.get("what_the_tone_should_do") else None,
            ) if x)
            tip = " ".join(ev.get("practice_steps", [])[:2]) or "Play the native audio and copy its pitch."
        elif hints:
            first = next(iter(hints.values()))
            explanation, tip = first["likely_cause"], first["how_to_fix"]
        else:
            explanation = f"'{d['expected']}' sounded a little different from the target."
            tip = "Play the native audio and copy it."
        items.append({"word_index": d["word_index"], "expected": d["expected"], "heard": d.get("heard"),
                      "category": d.get("category", "other") if d.get("category") in CATEGORIES else "other",
                      "explanation": explanation, "tip": tip})
    if not items:
        summary = f"Nice work! '{target}' matched the native speaker. Keep it up."
    elif len(items) == 1:
        summary = f"Good effort! One thing to work on: '{items[0]['expected']}'."
    else:
        summary = f"Good effort! A few things to work on: {', '.join(repr(i['expected']) for i in items)}."
    return {"summary": summary, "play_native_audio": bool(items), "items": items}


def validate(feedback, n_words):
    """Return an error message, or None if the feedback is acceptable."""
    for item in feedback["items"]:
        if item["category"] not in CATEGORIES:
            return f"bad category {item['category']!r}"
        if not 0 <= item["word_index"] < n_words:
            return f"word_index {item['word_index']} out of range"
    return None


def get_feedback(target, meaning, transcript, confidence=None, detected_differences=None, model=None):
    """Ask the LLM to explain the detected differences. One retry on a bad response."""
    from anthropic import Anthropic  # imported here so the code above can be tested without it

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            'ANTHROPIC_API_KEY is not set. Add it to backend/.env or set it in your environment.'
        )

    client = Anthropic(api_key=api_key)
    diffs = (
        find_differences(target, transcript)
        if detected_differences is None
        else detected_differences
    )
    message = {
        "target_word": target,
        "english_meaning": meaning,
        "transcript": transcript,
        "detected_differences": diffs,
        "recogniser_confidence": confidence,
    }
    for _ in range(2):
        resp = client.messages.create(
            model=model or LLM_MODEL,
            max_tokens=MAX_OUTPUT_TOKENS,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": json.dumps(message, ensure_ascii=False)}],
            output_config={
                "effort": EFFORT,
                "format": {"type": "json_schema", "schema": FEEDBACK_SCHEMA},
            },
        )
        if resp.stop_reason == "max_tokens":  # cut off, so the JSON is not complete
            continue
        try:
            feedback = json.loads(resp.content[0].text)
        except (IndexError, AttributeError, json.JSONDecodeError):
            continue
        if validate(feedback, len(target.split())) is None:
            feedback["items"] = feedback["items"][:MAX_ITEMS]
            return {"detected_differences": diffs, "feedback": feedback}
    raise RuntimeError("LLM did not return valid feedback after one retry")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PhoWhisper transcript -> LLM feedback")
    parser.add_argument("audio")
    parser.add_argument("--target", required=True, help="the word or phrase the learner should say")
    parser.add_argument("--meaning", default="", help="English meaning")
    args = parser.parse_args()

    from transcribe import analyse  # loads PhoWhisper

    asr = analyse(args.audio)
    print("Transcript:", asr["text"])
    result = get_feedback(
        args.target, args.meaning, asr["text"],
        {"mean": asr["mean_confidence"], "min": asr["min_confidence"]},
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))