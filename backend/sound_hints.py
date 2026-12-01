"""Likely cause and fix for common sound mistakes by English speakers learning Northern Vietnamese.

find_differences() says WHICH part of a word differed (first sound, vowel, ending sound).
This table says WHY it probably happened and HOW to fix it, in plain words, so the LLM
explains a known pattern instead of guessing. Plain code, no LLM.
"""

# (part, expected, set of heard values or "*" for anything) -> (likely cause, how to fix)
# "" means no sound there (e.g. the ending was dropped).
INITIAL_HINTS = [
    ("đ", {"ch", "tr", "t", "th"},
     "đ was probably said too hard, with a puff of air, like an English 'd' at the start of a word.",
     "Make đ soft and buzzing: let your voice hum through it and keep air from puffing out. "
     "Hold your hand in front of your mouth: you should feel almost nothing."),
    ("đ", {"d", "gi", "r", "n", "l"},
     "đ needs the tip of your tongue to touch just behind your top teeth.",
     "Press your tongue tip behind your top teeth and let your voice buzz as you release it."),
    ("t", {"th"},
     "Vietnamese t has no puff of air. With a puff it sounds like th.",
     "Say the 't' in 'stop' (no puff), not the 't' in 'top'. Hand in front of your mouth: no air."),
    ("t", {"đ", "d"},
     "t came out too soft, with your voice buzzing.",
     "Keep t crisp and quiet: no buzz and no puff of air."),
    ("th", {"t", "đ"},
     "Vietnamese th is a t with a puff of air (it is never the 'th' in 'think').",
     "Say it like the 't' in English 'top', with a clear puff of air."),
    ("b", {"p", "ph", "m"},
     "Vietnamese b is soft and buzzing. Said too hard it sounds like p.",
     "Close your lips and let your voice hum before you open them."),
    ("ph", {"p", "b"},
     "ph is an 'f' sound, not a p.",
     "Say it like the 'f' in 'fun'."),
    ("v", {"b", "ph"},
     "v needs your top teeth on your bottom lip.",
     "Rest your top teeth on your bottom lip and buzz, like English 'v'."),
    ("d", {"đ", "t"},
     "In Northern Vietnamese, d sounds like English 'z', not 'd'.",
     "Say it like the 'z' in 'zoo'."),
    ("gi", {"đ", "t"},
     "In Northern Vietnamese, gi sounds like English 'z'.",
     "Say it like the 'z' in 'zoo'."),
    ("r", {"đ", "t", "l"},
     "In Northern Vietnamese, r sounds like English 'z'.",
     "Say it like the 'z' in 'zoo'."),
    ("ch", {"t", "đ", "d"},
     "ch (and tr) is made with the middle of the tongue, not the tip.",
     "Press the middle of your tongue against the roof of your mouth and say a soft 'ch' with no puff."),
    ("tr", {"t", "đ", "d"},
     "In Northern Vietnamese, tr sounds the same as ch, made with the middle of the tongue.",
     "Press the middle of your tongue against the roof of your mouth and say a soft 'ch' with no puff."),
    ("ng", {"", "n", "g", "nh", "h"},
     "English never starts a word with 'ng', so it often gets dropped or turned into n or g.",
     "Say 'singing', then say just the end, 'nging'. Start the word from that humming 'ng'."),
    ("ngh", {"", "n", "g", "nh", "h"},
     "English never starts a word with 'ng', so it often gets dropped or turned into n or g.",
     "Say 'singing', then say just the end, 'nging'. Start the word from that humming 'ng'."),
    ("nh", {"", "n", "ng", "gi", "d"},
     "nh is one sound, like the 'ny' in 'canyon'.",
     "Say 'canyon', then start the word with just its 'ny' sound."),
    ("kh", {"c", "k", "h", "g"},
     "kh is a soft, raspy sound from the back of the throat, like the end of Scottish 'loch'.",
     "Breathe out roughly at the back of your throat without closing it completely."),
    ("g", {"c", "k", "kh"},
     "g came out too hard, like a k.",
     "Keep g soft and let your voice buzz through it."),
    ("gh", {"c", "k", "kh"},
     "g came out too hard, like a k.",
     "Keep g soft and let your voice buzz through it."),
    ("c", {"g", "gh", "kh"},
     "c (and k) is a crisp sound with no buzz and no puff.",
     "Say the 'k' in 'skip', not the 'k' in 'kip'."),
    ("k", {"g", "gh", "kh"},
     "c (and k) is a crisp sound with no buzz and no puff.",
     "Say the 'k' in 'skip', not the 'k' in 'kip'."),
    ("qu", {"c", "k", "g", "h"},
     "qu is a 'kw' sound; the 'w' part got lost.",
     "Round your lips as you start, like 'kw' in 'quick'."),
    ("h", {""},
     "The h at the start was too quiet to hear.",
     "Breathe out gently before the vowel, like English 'h'."),
    ("l", {"n"},
     "l came out like n.",
     "Keep the air flowing over the sides of your tongue, and don't let it go through your nose."),
    ("n", {"l"},
     "n came out like l.",
     "Let the sound go through your nose, as in 'no'."),
]

FINAL_HINTS = [
    ("c", "*",
     "Vietnamese endings like c stop the sound without letting it go. English speakers often drop them or pop them.",
     "Finish by pressing the back of your tongue against the roof of your mouth, and just stop. No puff."),
    ("t", "*",
     "Vietnamese endings like t stop the sound without letting it go. English speakers often drop them or pop them.",
     "Finish with your tongue tip touching behind your top teeth, and just stop. No puff."),
    ("p", "*",
     "Vietnamese endings like p stop the sound without letting it go. English speakers often drop them or pop them.",
     "Finish by closing your lips, and keep them closed. No puff."),
    ("ch", "*",
     "The ending ch is a short stop, a bit like a quick 'k' after an 'i' sound.",
     "Finish by stopping the sound sharply at the back of your mouth. Don't add a 'ch' puff."),
    ("ng", {"", "n", "nh", "m"},
     "The ending ng is made at the back of the mouth, like the end of 'sing'.",
     "Finish like 'sing', not 'sin'. After o, ô or u, also close your lips at the end."),
    ("nh", {"", "n", "ng"},
     "The ending nh (as in 'anh') sounds a little like 'ayng'.",
     "Finish with the middle of your tongue up, like a short 'eye-ng'."),
    ("n", {"", "ng", "nh", "m"},
     "The ending n needs the tongue tip.",
     "Finish with your tongue tip behind your top teeth, like the end of 'sin'."),
    ("m", {"", "n", "ng"},
     "The ending m needs your lips closed.",
     "Close your lips at the end, like the end of 'him'."),
    ("", "*",
     "An extra ending sound was added.",
     "Stop cleanly after the vowel without adding anything."),
]

# vowel letter in the target -> (likely cause, how to fix)
VOWEL_HINTS = {
    "ư": ("ư is like 'oo' but with your lips spread, not rounded.",
          "Say 'oo', then smile while keeping your tongue in the same place."),
    "ơ": ("ơ is like the 'u' in 'fur', without the r.",
          "Relax your mouth and say 'uh', a little longer."),
    "â": ("â is a short 'uh', like the 'u' in 'but'.",
          "Keep it short and relaxed, like 'but' without the b and t."),
    "ă": ("ă is a very short 'a'.",
          "Say 'a' as in 'father', but cut it short."),
    "ô": ("ô is a pure 'oh' with rounded lips, with no 'w' at the end.",
          "Round your lips and hold 'oh' steady without sliding into 'ow'."),
    "o": ("o is an open 'aw', like in 'saw'.",
          "Open your mouth wider and say 'aw'."),
    "ê": ("ê is a pure 'ay' with no 'y' at the end.",
          "Say the 'e' in 'hey' but hold it steady without sliding."),
    "e": ("e is an open 'e', like in 'bed' but with your mouth wider.",
          "Drop your jaw a little and say 'eh'."),
}
GENERIC_VOWEL = ("The vowel sounded different from the target.",
                 "Play the native audio and copy the vowel, holding it steady.")
MISSING_WORD = ("The app didn't catch this word at all.",
                "Say every word clearly and don't let the end of the phrase trail off.")


def _match(table, expected, heard):
    for exp, heard_set, cause, fix in table:
        if exp == expected and (heard_set == "*" or heard in heard_set):
            return {"likely_cause": cause, "how_to_fix": fix}
    return None


def sound_hints(expected_parts, heard_parts, differing_parts):
    """Return {part: {likely_cause, how_to_fix}} for the parts that differed."""
    hints = {}
    if "initial" in differing_parts:
        h = _match(INITIAL_HINTS, expected_parts["initial"], heard_parts["initial"])
        if h:
            hints["initial"] = h
    if "final" in differing_parts:
        h = _match(FINAL_HINTS, expected_parts["final"], heard_parts["final"])
        if h:
            hints["final"] = h
    if "vowel" in differing_parts:
        exp, heard = expected_parts["vowel"], heard_parts["vowel"]
        letter = next((ch for ch in exp if ch in VOWEL_HINTS and ch not in heard), None)
        cause, fix = VOWEL_HINTS[letter] if letter else GENERIC_VOWEL
        hints["vowel"] = {"likely_cause": cause, "how_to_fix": fix}
    return hints


def missing_word_hint():
    cause, fix = MISSING_WORD
    return {"word": {"likely_cause": cause, "how_to_fix": fix}}
