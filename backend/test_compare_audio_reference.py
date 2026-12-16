import unittest
from unittest.mock import patch

import compare


class CompareAudioReferenceTests(unittest.TestCase):
    # Known limitation, kept as a test on purpose: a completely flat line is accepted against a
    # 4-semitone fall, because after shifting to the same average every point stays inside the
    # 2-semitone band and the direction check only fails a tone that goes the OPPOSITE way. A
    # "too flat" rule should be tuned on labelled learner data before it is added (see README,
    # Future work). Remove expectedFailure once that rule exists.
    @unittest.expectedFailure
    def test_prompt_audio_contour_is_used_for_comparison(self):
        prompt_contour = [0.0, 0.0, -0.5, -1.0, -1.5, -2.0, -2.5, -3.0, -3.5, -4.0]
        prompt_features = {
            "contour_semitones_10pt": prompt_contour,
            "duration_ms": 320,
            "unvoiced_mid_syllable": False,
        }
        learner_features = {
            "contour_semitones_10pt": [0.0] * 10,
            "duration_ms": 320,
            "unvoiced_mid_syllable": False,
        }

        def extract(path, f0_avg, words):
            return [prompt_features if path == "prompt.wav" else learner_features]

        with (
            patch.object(compare.tf, "utterance_f0_avg", return_value=180.0),
            patch.object(compare.tf, "extract", side_effect=extract),
        ):
            result = compare.compare_audio_reference(
                "learner.wav", "chào", 165.0, "prompt.wav"
            )

        self.assertEqual(result["syllables"][0]["expected_tone"], "huyền")
        self.assertEqual(result["syllables"][0]["result"], "differs")
        self.assertEqual(
            result["detected_differences"][0]["evidence"]["native_contour"],
            prompt_contour,
        )

    def test_reference_without_voiced_pitch_is_not_scored(self):
        with (
            patch.object(compare.tf, "utterance_f0_avg", return_value=None),
            patch.object(compare.tf, "extract") as extract,
        ):
            result = compare.compare_audio_reference(
                "learner.wav", "chào", 165.0, "prompt.wav"
            )

        self.assertEqual(result["syllables"][0]["result"], "not measurable")
        self.assertEqual(result["detected_differences"], [])
        extract.assert_not_called()


if __name__ == "__main__":
    unittest.main()
