"""Developer-only reference recording: clips are saved in the split_100.m layout, outside the repo.

    python3 -m unittest test_reference_recording
"""
import subprocess
import tempfile
import unittest
import wave
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

import reference_recording as rr


def make_audio(path):
    """One second of a 220 Hz tone as webm (what the browser sends)."""
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=220:duration=1",
                    "-c:a", "libopus", str(path)], check=True, capture_output=True)
    return path.read_bytes()


class ReferenceRecordingTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        (self.dir / "phrases.csv").write_text('"num","text","syllables"\n1,"Xin chào",2\n2,"Cảm ơn",2\n',
                                              encoding="utf-8")
        rr.ENABLED = True
        rr.PHRASES_CSV = self.dir / "phrases.csv"
        rr.RECORDINGS_DIR = self.dir / "rec"
        (rr.RECORDINGS_DIR / "speaker1").mkdir(parents=True)                      # speaker1 has signed the form
        (rr.RECORDINGS_DIR / "speaker1/registration.json").write_text("{}")
        app = FastAPI()
        app.include_router(rr.router)
        self.client = TestClient(app)
        self.audio = make_audio(self.dir / "in.webm")

    def post(self, speaker="speaker1", round_id="round1", num=1):
        return self.client.post(f"/reference-recording/{speaker}/{round_id}/{num}",
                                files={"audio": ("clip.webm", self.audio)})

    def test_save_writes_mono_48k_wav_in_build_reference_layout(self):
        self.assertEqual(self.post().status_code, 201)
        with wave.open(str(self.dir / "rec/speaker1/round1/001.wav")) as w:
            self.assertEqual((w.getnchannels(), w.getframerate()), (1, 48000))

    def test_list_marks_recorded_phrases(self):
        self.post(num=2)
        phrases = self.client.get("/reference-recording/speaker1/round1").json()["phrases"]
        self.assertEqual([p["recorded"] for p in phrases], [False, True])

    def test_redo_replaces_the_clip(self):
        self.post()
        self.assertEqual(self.post().status_code, 201)
        self.assertEqual(len(list((self.dir / "rec/speaker1/round1").iterdir())), 1)

    def test_needs_a_signed_form(self):
        self.assertEqual(self.post(speaker="unsigned").status_code, 403)
        self.assertFalse((self.dir / "rec/unsigned").exists())

    def test_off_unless_enabled(self):
        rr.ENABLED = False
        self.assertEqual(self.post().status_code, 403)
        self.assertEqual(self.client.get("/reference-recording/speaker1/round1").status_code, 403)

    def test_rejects_bad_names_and_unknown_phrases(self):
        self.assertEqual(self.post(speaker="Du..ong").status_code, 400)
        self.assertEqual(self.post(round_id="x").status_code, 400)
        self.assertEqual(self.post(num=99).status_code, 404)

    def test_unreadable_audio_is_rejected(self):
        self.audio = b"not audio"
        self.assertEqual(self.post().status_code, 400)


if __name__ == "__main__":
    unittest.main()
