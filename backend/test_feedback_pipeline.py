import unittest

from feedback import combine_differences


class CombineDifferencesTests(unittest.TestCase):
    def test_native_contour_cancels_transcript_tone_mismatch(self):
        result = combine_differences(
            "ma",
            "má",
            {"syllables": [{"word_index": 0, "result": "matches native"}]},
        )

        self.assertEqual(result, [])

    def test_acoustic_tone_difference_is_included_even_if_transcript_matches(self):
        evidence = {"outside_native_range": ["points 1-3 (start), too low by up to 2.0 semitones"]}
        result = combine_differences(
            "chào",
            "chào",
            {
                "detected_differences": [{
                    "word_index": 0,
                    "expected": "chào",
                    "expected_tone": "huyền",
                    "evidence": evidence,
                }]
            },
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["category"], "tone")
        self.assertEqual(result[0]["heard"], "chào")
        self.assertEqual(result[0]["source"], "acoustic")
        self.assertEqual(result[0]["acoustic_evidence"], evidence)


if __name__ == "__main__":
    unittest.main()
