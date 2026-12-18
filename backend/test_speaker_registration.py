"""The reference-speaker form: what it offers, what it rejects, and what it saves.

    python3 -m unittest test_speaker_registration
"""
import base64
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

import reference_recording as rr
import speaker_options

# a 1x1 PNG
PNG = base64.b64encode(bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
    "0000000d49444154789c6360000002000001e221bc330000000049454e44ae426082")).decode()


def form(**changes):
    body = {"name_vi": "Nguyễn Văn An", "date_of_birth": "1995-04-12", "gender": "female", "country": "AU",
            "country_other": None, "home_city": "Hà Nội", "home_province": "Hà Nội", "dialect": "northern",
            "consent_version": speaker_options.CONSENT_VERSION, "consent_agreed": True,
            "signature_png": "data:image/png;base64," + PNG}
    body.update(changes)
    return body


class RegistrationTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        rr.ENABLED = True
        rr.RECORDINGS_DIR = self.dir
        app = FastAPI()
        app.include_router(rr.router)
        self.client = TestClient(app)

    def register(self, speaker="speaker1", **changes):
        return self.client.post(f"/reference-recording/{speaker}/registration", json=form(**changes))

    def test_options_list_63_provinces_and_the_choices(self):
        options = self.client.get("/reference-recording/options").json()
        self.assertEqual(sum(len(g["names"]) for g in options["provinces"]), 63)
        self.assertEqual([d["value"] for d in options["dialects"]][0], "northern")
        self.assertEqual(options["consent"]["version"], speaker_options.CONSENT_VERSION)

    def test_signed_form_is_saved_with_the_signature_image(self):
        self.assertEqual(self.register().status_code, 201)
        saved = json.loads((self.dir / "speaker1/registration.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["name_vi"], "Nguyễn Văn An")
        self.assertNotIn("signature_png", saved)
        self.assertTrue((self.dir / "speaker1/signature.png").read_bytes().startswith(b"\x89PNG"))
        self.assertTrue(self.client.get("/reference-recording/speaker1").json()["registered"])
        self.assertFalse(self.client.get("/reference-recording/other").json()["registered"])

    def test_a_signed_form_is_never_overwritten(self):
        self.register()
        self.assertEqual(self.register(name_vi="Someone Else").status_code, 409)
        saved = json.loads((self.dir / "speaker1/registration.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["name_vi"], "Nguyễn Văn An")

    def test_rejects_answers_not_on_the_lists(self):
        for bad in ({"home_province": "Atlantis"}, {"dialect": "klingon"}, {"gender": "x"}, {"country": "ZZ"}):
            self.assertEqual(self.register(**bad).status_code, 400, bad)

    def test_other_country_needs_a_name(self):
        self.assertEqual(self.register(country="other").status_code, 400)
        self.assertEqual(self.register(country="other", country_other="Japan").status_code, 201)

    def test_needs_consent_current_text_and_a_real_signature(self):
        self.assertEqual(self.register(consent_agreed=False).status_code, 400)
        self.assertEqual(self.register(consent_version="old").status_code, 400)
        self.assertEqual(self.register(signature_png="").status_code, 400)
        self.assertEqual(self.register(signature_png="data:image/png;base64,bm90IGEgcG5n").status_code, 400)
        self.assertFalse((self.dir / "speaker1").exists())

    def test_speakers_must_be_adults_with_a_name(self):
        self.assertEqual(self.register(date_of_birth=str(date.today())).status_code, 400)
        self.assertEqual(self.register(name_vi="  ").status_code, 400)
        self.assertEqual(self.register(date_of_birth="1850-01-01").status_code, 400)

    def test_off_unless_enabled(self):
        rr.ENABLED = False
        self.assertEqual(self.register().status_code, 403)
        self.assertEqual(self.client.get("/reference-recording/options").status_code, 403)


if __name__ == "__main__":
    unittest.main()
