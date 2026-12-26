import unittest

from engine.tests.helpers import make_project
from evaluation.bugs import make_bugs

CODE = """class A {
    int f(int x) {
        log(x);
        if (x >= 5) {
            return x * 2;
        }
        return true ? x : 0;
    }
}
"""


class BugsTest(unittest.TestCase):
    def test_every_rule_makes_one_change(self):
        bugs = make_bugs(make_project(self, {"main/A.java": CODE}))
        self.assertEqual(
            ["", "if (x > 5) {", "if (x >= 6) {", "return x / 2;", "return x * 3;",
             "return false ? x : 0;", "return true ? x : 1;"],
            [bug["after"] for bug in bugs])
        self.assertTrue(all(bug["code"] != CODE for bug in bugs))


if __name__ == "__main__":
    unittest.main()
