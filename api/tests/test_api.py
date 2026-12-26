import unittest

from fastapi.testclient import TestClient

from api.main import MAX_DIFF, app

client = TestClient(app)


class ApiTest(unittest.TestCase):
    def test_every_sample_can_be_analysed(self):
        samples = client.get("/api/samples").json()
        self.assertEqual(3, len(samples))
        for sample in samples:
            response = client.post("/api/analyse", json={"diff": sample["diff"]})
            self.assertEqual(200, response.status_code, sample["name"])
            self.assertTrue(response.json()["tests"], sample["name"])

    def test_text_that_is_not_a_diff_gets_a_clear_message(self):
        response = client.post("/api/analyse", json={"diff": "hello"})
        self.assertEqual(400, response.status_code)
        self.assertIn("not a Git diff", response.json()["detail"])

    def test_too_long_text_is_refused(self):
        response = client.post("/api/analyse", json={"diff": "x" * (MAX_DIFF + 1)})
        self.assertEqual(400, response.status_code)
        self.assertIn("too long", response.json()["detail"])


if __name__ == "__main__":
    unittest.main()
