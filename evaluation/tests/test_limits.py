import unittest

from evaluation.limits import CASES, is_missed


class LimitsTest(unittest.TestCase):
    def test_the_documented_limits_are_still_true(self):
        # If the engine learns one of these, the documents must be updated too.
        for name, case in CASES.items():
            self.assertTrue(is_missed(*case), name)


if __name__ == "__main__":
    unittest.main()
