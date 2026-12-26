import tempfile
import unittest
from pathlib import Path

import httpx

from engine import explain as ai

RESULT = {
    "changed": ["Tax.taxFor"],
    "affected": {"Bill.total": ["Bill.total", "Tax.taxFor"]},
    "tests": ["BillTest.adds"],
    "total_tests": 3,
    "uncovered": [],
    "not_checked": ["secret/pasted/path.txt"],
}
KEY = {"AI_API_KEY": "test-key"}
GOOD = {"steps": [{"type": "model_output", "content": [{"type": "text", "text": "Run one test."}]}]}


class FakeGemini:
    """Stands in for httpx.post, so tests need no key and no internet."""

    def __init__(self, status=200, body=GOOD):
        self.status, self.body, self.calls = status, body, []

    def __call__(self, url, **request):
        self.calls.append((url, request))
        return httpx.Response(self.status, json=self.body, request=httpx.Request("POST", url))


class ExplainTest(unittest.TestCase):
    def setUp(self):
        ai.cache.clear()
        self.addCleanup(ai.cache.clear)

    def test_good_reply_is_used(self):
        answer = ai.explain(RESULT, "en", KEY, FakeGemini())
        self.assertEqual(("Run one test.", "gemini"), (answer["text"], answer["source"]))

    def test_no_key_gives_the_basic_summary_without_calling(self):
        gemini = FakeGemini()
        answer = ai.explain(RESULT, "en", {}, gemini)
        self.assertEqual("basic", answer["source"])
        self.assertIn("Run 1 of 3 tests, from BillTest.", answer["text"])
        self.assertEqual([], gemini.calls)

    def test_used_up_limit_gives_the_basic_summary(self):
        answer = ai.explain(RESULT, "en", KEY, FakeGemini(status=429))
        self.assertEqual(("basic", "the free limit is used up"), (answer["source"], answer["reason"]))

    def test_odd_reply_gives_the_basic_summary(self):
        for body in ({}, {"steps": []}, {"steps": None}, []):
            self.assertEqual("basic", ai.explain(RESULT, "en", KEY, FakeGemini(body=body))["source"], body)

    def test_japanese_basic_summary(self):
        self.assertIn("3件のテストのうち1件", ai.explain(RESULT, "ja", {})["text"])

    def test_only_names_are_sent_and_the_key_stays_in_the_header(self):
        gemini = FakeGemini()
        answer = ai.explain(RESULT, "en", KEY, gemini)
        url, request = gemini.calls[0]
        sent = url + str(request["json"])
        self.assertNotIn("secret/pasted/path.txt", sent)
        self.assertNotIn("test-key", sent + str(answer))
        self.assertEqual({"x-goog-api-key": "test-key"}, request["headers"])

    def test_only_successful_answers_are_remembered(self):
        failing = FakeGemini(status=500)
        ai.explain(RESULT, "en", KEY, failing)
        ai.explain(RESULT, "en", KEY, failing)
        self.assertEqual(2, len(failing.calls))
        working = FakeGemini()
        ai.explain(RESULT, "en", KEY, working)
        ai.explain(RESULT, "en", KEY, working)
        self.assertEqual(1, len(working.calls))
        ai.explain(RESULT, "ja", KEY, working)
        self.assertEqual(2, len(working.calls))

    def test_settings_come_from_the_env_file(self):
        with tempfile.TemporaryDirectory() as folder:
            env = Path(folder, ".env")
            env.write_text('# comment\nAI_MODEL="some-model"\n')
            self.assertEqual("some-model", ai.read_settings(env)["AI_MODEL"])


if __name__ == "__main__":
    unittest.main()
