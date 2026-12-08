"""Survey answers are saved one JSON line each, outside the repo, with the app's verdict beside item ratings.

    python3 -m unittest test_survey
"""
import json
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

import api


class SurveyTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        api.SURVEY_DIR = self.dir
        self.client = TestClient(api.app)          # no "with": skips the model warm-up
        api.sessions["sess_test"] = {"session_id": "sess_test"}
        api.attempts["att_test"] = {"attempt_id": "att_test", "status": "done", "transcript": "xin chào",
                                    "feedback": {"summary": "Good", "tone_check": []}, "pipeline": None}

    def lines(self):
        return [json.loads(line) for line in (self.dir / "sess_test.jsonl").read_text().splitlines()]

    def test_item_answer_saved_with_app_verdict(self):
        response = self.client.post("/survey", json={
            "session_id": "sess_test", "part": "item", "prompt_id": "native_001", "attempt_id": "att_test",
            "answers": {"understood": "yes", "helpful": 4, "judged_correctly": "not_sure", "extra": "loved it"}})
        self.assertEqual(response.status_code, 201)
        [row] = self.lines()
        self.assertEqual(row["answers"]["helpful"], 4)
        self.assertEqual(row["app_verdict"]["summary"], "Good")

    def test_answers_append(self):
        for part in ("background", "final"):
            self.client.post("/survey", json={"session_id": "sess_test", "part": part, "answers": {"x": "y"}})
        self.assertEqual([row["part"] for row in self.lines()], ["background", "final"])

    def test_unknown_session_rejected(self):
        response = self.client.post("/survey", json={"session_id": "nope", "part": "final", "answers": {}})
        self.assertEqual(response.status_code, 404)

    def test_item_needs_prompt(self):
        response = self.client.post("/survey", json={"session_id": "sess_test", "part": "item", "answers": {}})
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
