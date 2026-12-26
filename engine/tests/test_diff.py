import unittest

from engine.diff import changed_methods, files_not_checked
from engine.parse import parse_project
from engine.tests.helpers import make_diff, make_project

CODE = """import java.util.List;

class Tax {
    static final int PERCENT = 10;

    int taxFor(int amount) {
        return amount * PERCENT / 100;
    }

    int zero() {
        return 0;
    }
}
"""


class DiffTest(unittest.TestCase):
    def changed(self, new_code):
        project = make_project(self, {"Tax.java": CODE})
        return changed_methods(make_diff("Tax.java", CODE, new_code), parse_project(project), project)

    def test_edit_inside_a_method_marks_that_method(self):
        self.assertEqual({"Tax.taxFor"}, self.changed(CODE.replace("/ 100", "/ 101")))

    def test_line_added_inside_a_method_marks_that_method(self):
        new = CODE.replace("        return 0;", "        int x = 0;\n        return 0;")
        self.assertEqual({"Tax.zero"}, self.changed(new))

    def test_field_edit_marks_every_method(self):
        self.assertEqual({"Tax.taxFor", "Tax.zero"}, self.changed(CODE.replace("= 10;", "= 8;")))

    def test_import_edit_marks_nothing(self):
        self.assertEqual(set(), self.changed(CODE.replace("java.util.List", "java.util.Map")))

    def test_diff_that_does_not_match_the_code_is_rejected(self):
        project = make_project(self, {"Tax.java": CODE.replace("= 10;", "= 8;")})
        diff = make_diff("Tax.java", CODE, CODE.replace("= 10;", "= 8;"))
        with self.assertRaises(ValueError):
            changed_methods(diff, parse_project(project), project)

    def test_files_outside_the_project_are_reported(self):
        project = make_project(self, {"Tax.java": CODE})
        classes = parse_project(project)
        other = make_diff("Other.java", "a\n", "b\n")
        new_file = "--- /dev/null\n+++ b/src/New.java\n@@ -0,0 +1 @@\n+class New {}\n"
        self.assertEqual(["src/Other.java", "src/New.java"], files_not_checked(other + new_file, classes))
        self.assertEqual([], files_not_checked(make_diff("Tax.java", CODE, CODE + "\n"), classes))

    def test_text_that_is_not_a_diff_is_rejected(self):
        with self.assertRaises(ValueError):
            changed_methods("hello", {}, ".")


if __name__ == "__main__":
    unittest.main()
