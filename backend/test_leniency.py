"""Recognition leniency: PhoWhisper mishearings of correctly-said words shouldn't become feedback."""
import unittest

from feedback import apply_recognition_leniency, combine_differences


def diffs(target, heard, conf, acoustic=None):
    return apply_recognition_leniency(combine_differences(target, heard, acoustic), conf)


class LeniencyTests(unittest.TestCase):
    def test_dat_misheard_as_dat_with_short_a_is_dropped(self):
        # "đắt" -> "đạt": vowel ă/a is a common swap; the tone mark is ignored because pitch ran
        acoustic = {"syllables": [{"word_index": 0, "result": "matches native"},
                                  {"word_index": 1, "result": "matches native"}]}
        self.assertEqual(diffs("Đắt quá!", "đạt quá", [0.7, 0.95], acoustic), [])

    def test_transcript_tone_ignored_when_pitch_was_unclear(self):
        acoustic = {"syllables": [{"word_index": 0, "result": "not measurable"}]}
        self.assertEqual(diffs("Đắt", "đặt", [0.9], acoustic), [])

    def test_transcript_tone_kept_without_pitch_check(self):
        out = diffs("má", "mà", [0.95])
        self.assertEqual(out[0]["differing_parts"], ["tone"])

    def test_u_heard_for_o_circumflex_is_dropped_when_unsure(self):
        # study feedback: "ô" was heard as "u" on correct speech
        self.assertEqual(diffs("tô", "tu", [0.8]), [])

    def test_confident_real_consonant_error_is_kept(self):
        out = diffs("Ngon", "gon", [0.95])          # ng -> g is not a common mishearing
        self.assertEqual(out[0]["differing_parts"], ["initial"])

    def test_commonly_swapped_final_needs_high_confidence(self):
        self.assertEqual(diffs("Đắt", "đắc", [0.7]), [])          # t/c swap, not confident: dropped
        self.assertEqual(diffs("Đắt", "đắc", [0.95])[0]["differing_parts"], ["final"])   # confident: kept

    def test_unsure_single_difference_is_dropped(self):
        self.assertEqual(diffs("Ngon", "gon", [0.4]), [])

    def test_unsure_many_differences_become_unclear(self):
        out = diffs("Đắt", "chợt", [0.4])
        self.assertTrue(out[0].get("unclear_word"))

    def test_d_heard_as_ch_kept_when_confident(self):
        out = diffs("Đắt", "chắt", [0.95])          # hard, aspirated đ: a real, common learner error
        self.assertEqual(out[0]["differing_parts"], ["initial"])
        self.assertIn("initial", out[0].get("sound_hints", {}))

    def test_middling_confidence_is_marked_unsure(self):
        out = diffs("Ngon", "gon", [0.7])
        self.assertEqual(out[0].get("heard_certainty"), "unsure")

    def test_acoustic_tone_survives(self):
        acoustic = {"syllables": [{"word_index": 0, "result": "differs"}],
                    "detected_differences": [{"word_index": 0, "expected": "đắt", "expected_tone": "sắc",
                                              "evidence": {"x": 1}}]}
        out = diffs("Đắt", "đắt", [0.9], acoustic)
        self.assertEqual(out[0]["differing_parts"], ["tone"])
        self.assertEqual(out[0]["source"], "acoustic")




class AlignmentTests(unittest.TestCase):
    """A dropped or extra word only affects itself, not every word after it."""

    def test_dropped_word_in_phrase(self):
        from feedback import find_differences
        out = find_differences("Có trả bằng thẻ được không?", "có trả thẻ được không")
        self.assertEqual([(d["expected"], d["heard"]) for d in out], [("bằng", None)])

    def test_extra_word_is_ignored(self):
        from feedback import find_differences
        self.assertEqual(find_differences("Cho tôi hai cốc trà đá", "cho tôi hai cái cốc trà đá"), [])

    def test_confidence_follows_the_matched_word(self):
        # "bằng" dropped and "thẻ" heard as "thé" with low confidence (heard word 2 -> 0.4). Matching by
        # position would look up confidence for word 3 (none) and keep the doubtful tone; aligned, the
        # unsure single difference is dropped and only the missing "bằng" remains.
        out = diffs("Có trả bằng thẻ", "có trả thé", [0.95, 0.95, 0.4])
        self.assertEqual([d["expected"] for d in out], ["bằng"])


class LocalFeedbackTests(unittest.TestCase):
    def test_no_issues(self):
        from feedback import local_feedback
        fb = local_feedback("Xin chào", [])
        self.assertEqual(fb["items"], [])
        self.assertIn("Nice", fb["summary"])
        self.assertFalse(fb["play_native_audio"])     # nothing to fix: no native audio

    def test_uses_hints_and_evidence(self):
        from feedback import local_feedback
        d = diffs("Đắt", "chắt", [0.95])
        fb = local_feedback("Đắt", d)
        self.assertEqual(fb["items"][0]["category"], "initial_consonant")
        self.assertIn("đ", fb["items"][0]["explanation"])
        ev = {"what_the_learner_did": "their voice stayed fairly flat",
              "what_the_tone_should_do": "the sắc (rising) tone goes up at the end",
              "practice_steps": ["Start low.", "Slide up."]}
        fb = local_feedback("tá", [{"word_index": 0, "expected": "tá", "category": "tone", "acoustic_evidence": ev}])
        self.assertIn("goes up at the end", fb["items"][0]["explanation"])
        self.assertEqual(fb["items"][0]["tip"], "Start low. Slide up.")
        self.assertTrue(fb["play_native_audio"])      # something to fix: offer the native audio


if __name__ == "__main__":
    unittest.main()
