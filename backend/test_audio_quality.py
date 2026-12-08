"""Recording quality check: a normal recording passes; quiet, clipped and noisy ones are caught.

    python3 -m unittest test_audio_quality
"""
import tempfile
import unittest
import wave

import numpy as np

from audio_quality import check

SR = 16000


def recording(gain=0.3, noise=0.0, seed=0):
    """0.5 s quiet, 1 s of a 'voice' (200 Hz with harmonics, varying loudness), 0.5 s quiet."""
    rng = np.random.default_rng(seed)
    t = np.arange(SR) / SR
    voice = sum(np.sin(2 * np.pi * 200 * k * t) / k for k in (1, 2, 3)) * (0.6 + 0.4 * np.sin(2 * np.pi * 2 * t))
    y = np.concatenate([np.zeros(SR // 2), gain * voice / np.abs(voice).max(), np.zeros(SR // 2)])
    y = y + rng.normal(0, 1e-4 + noise, len(y))
    f = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    with wave.open(f.name, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    return f.name


class AudioQuality(unittest.TestCase):
    def test_normal_recording_passes(self):
        self.assertIsNone(check(recording()))

    def test_quiet(self):
        self.assertEqual(check(recording(gain=0.002))["code"], "AUDIO_TOO_QUIET")

    def test_clipped(self):
        self.assertEqual(check(recording(gain=5.0))["code"], "AUDIO_CLIPPED")

    def test_noisy(self):
        self.assertEqual(check(recording(noise=0.08))["code"], "AUDIO_TOO_NOISY")


if __name__ == "__main__":
    unittest.main()
