import sys
import unittest

from evaluation.run import name_rule, read_reply, run_limited, scores

ALL = ["ATest.one", "ATest.two", "BTest.one", "BTest.two"]


class RunTest(unittest.TestCase):
    def test_scores_on_made_up_bugs(self):
        rows = [{"failed": ["ATest.one", "BTest.one"], "picked": {"m": ["ATest.one"]}},
                {"failed": ["BTest.two"], "picked": {"m": ["ATest.one", "ATest.two"]}}]
        self.assertEqual({"caught": 1, "bugs": 2, "found": 1, "failed": 3, "skipped_percent": 62.5},
                         scores(rows, "m", 4))

    def test_name_rule_picks_the_matching_test_class(self):
        self.assertEqual(["ATest.one", "ATest.two"], name_rule({"class": "A"}, ALL))
        self.assertEqual([], name_rule({"class": "C"}, ALL))

    def test_made_up_names_are_separated(self):
        self.assertEqual((["ATest.one"], ["ATest.nine"]),
                         read_reply('```json\n["ATest.one", "ATest.nine"]\n```', ALL))

    def test_unreadable_reply(self):
        for reply in ("no idea", "[not json]", "[1, 2]"):
            self.assertIsNone(read_reply(reply, ALL), reply)

    def test_a_run_that_takes_too_long_is_stopped(self):
        self.assertIsNone(run_limited([sys.executable, "-c", "import time; time.sleep(30)"], 0.5))


if __name__ == "__main__":
    unittest.main()
