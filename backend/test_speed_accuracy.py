"""Tests for the GPU fallback in transcribe.py and the vowel-only (rhyme) cut in tone_features.py.

    python3 -m unittest test_speed_accuracy
"""
import unittest
from unittest import mock

import tone_features as tf
import transcribe


class GpuFallback(unittest.TestCase):
    def setUp(self):
        transcribe._FALLEN_BACK = False

    def tearDown(self):
        transcribe._FALLEN_BACK = False

    def test_gpu_failure_redoes_on_cpu_and_stays_there(self):
        calls = []

        def fake(path, model_id, device):
            calls.append(device)
            if device != "cpu":
                raise RuntimeError("MPS op not supported")
            return {"text": "xin chào"}

        with mock.patch.object(transcribe, "_pick_device", wraps=transcribe._pick_device), \
                mock.patch.object(transcribe, "ASR_DEVICE", "mps"), \
                mock.patch.object(transcribe, "_analyse", side_effect=fake):
            self.assertEqual(transcribe.analyse("a.wav")["text"], "xin chào")
            self.assertEqual(calls, ["mps", "cpu"])
            transcribe.analyse("b.wav")
            self.assertEqual(calls, ["mps", "cpu", "cpu"])     # no second GPU try

    def test_cpu_error_is_not_hidden(self):
        with mock.patch.object(transcribe, "ASR_DEVICE", "cpu"), \
                mock.patch.object(transcribe, "_analyse", side_effect=ValueError("bad audio")):
            with self.assertRaises(ValueError):
                transcribe.analyse("a.wav")


class RhymeCut(unittest.TestCase):
    def test_voiced_onsets(self):
        for w in ("đắt", "là", "mạ", "ngã", "nhỏ", "bánh", "gì", "vệ", "rảnh"):
            self.assertTrue(tf.voiced_onset(w), w)
        for w in ("tá", "chào", "xin", "sữa", "phê", "quá", "khỏe", "ơn", "ăn"):
            self.assertFalse(tf.voiced_onset(w), w)

    def test_cut_just_before_the_vowel(self):
        r = tf._rhyme_start("đắt", 0.50, 0.80, 0.58)
        self.assertAlmostEqual(r, 0.58 - tf.RHYME_MARGIN_S)

    def test_no_cut_for_voiceless_or_unknown_vowel(self):
        self.assertEqual(tf._rhyme_start("tá", 0.50, 0.80, 0.58), 0.50)
        self.assertEqual(tf._rhyme_start("đắt", 0.50, 0.80, None), 0.50)

    def test_bad_vowel_time_is_ignored(self):
        self.assertEqual(tf._rhyme_start("đắt", 0.50, 0.80, 0.75), 0.50)   # would cut most of it
        self.assertEqual(tf._rhyme_start("đắt", 0.50, 0.80, 0.45), 0.50)   # before the syllable

    def test_builders_pick_method_from_folder(self):
        old = tf._ACTIVE
        try:
            self.assertEqual(tf.segmenter_for_reference("backend/reference_align"), "align")
            self.assertEqual(tf.segmenter_for_reference("backend/reference/"), "energy")
        finally:
            tf._ACTIVE = old


if __name__ == "__main__":
    unittest.main()
