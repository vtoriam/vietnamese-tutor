"""nặng length: judged in single words, not in phrases.

    python3 -m unittest test_nang_length
"""
import unittest
from unittest import mock

import compare

FALL = [-2.6, -2.9, -3.1, -3.2, -3.2, -3.4, -3.5, -3.6, -3.8, -3.9]
FLAT = [1.1, 1.2, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8]


def native(word, tone, contour, dur):
    return {"syllable": word, "tone": tone, "contour_mean": contour, "contour_tolerance": [1.5] * 10,
            "duration_ms_range": dur, "voicing_break": "0/3"}


def learner(contour, dur):
    return {"contour_semitones_10pt": list(contour), "duration_ms": dur, "unvoiced_mid_syllable": False}


class NangLength(unittest.TestCase):
    def run_compare(self, text, ref_sylls, mine, ngang_ms=None):
        ref = {compare._key(text): {"num": 1, "syllables": ref_sylls}}
        with mock.patch.object(compare.tf, "extract", return_value=mine):
            return compare.compare("x.wav", text, 150.0, ref, learner_ngang_ms=ngang_ms)

    def test_long_nang_in_a_phrase_passes_on_pitch(self):
        # native "được" stored as 50-90 ms (a cut artefact); learner holds it 300 ms with the right shape
        res = self.run_compare("được không",
                               [native("được", "nặng", FALL, [50, 90]), native("không", "ngang", FLAT, [260, 310])],
                               [learner(FALL, 300), learner(FLAT, 280)], ngang_ms=350)
        self.assertEqual(res["syllables"][0]["result"], "matches native")
        self.assertFalse(res["syllables"][0]["evidence"]["duration_ms"]["outside_native_range"])

    def test_wrong_pitch_still_fails_in_a_phrase(self):
        res = self.run_compare("được không",
                               [native("được", "nặng", FALL, [50, 90]), native("không", "ngang", FLAT, [260, 310])],
                               [learner([-6, -5, -4, -3, -2, -1, 0, 1, 2, 3], 120), learner(FLAT, 280)])
        self.assertEqual(res["syllables"][0]["result"], "differs")

    def test_single_word_still_checks_length(self):
        res = self.run_compare("mạ", [native("mạ", "nặng", FALL, [180, 220])],
                               [learner(FALL, 400)], ngang_ms=400)      # as long as the learner's own "ma"
        self.assertEqual(res["syllables"][0]["result"], "differs")
        res = self.run_compare("mạ", [native("mạ", "nặng", FALL, [180, 220])],
                               [learner(FALL, 200)], ngang_ms=400)
        self.assertEqual(res["syllables"][0]["result"], "matches native")


if __name__ == "__main__":
    unittest.main()
