import unittest

import networkx as nx

from engine.cli import analyse
from engine.tests.helpers import make_diff, make_project
from engine.trace import trace

PRICE = """class Price {
    int get() {
        return 1;
    }
}
"""

PRICE_TEST = """class PriceTest {
    private int expected = 1;

    @BeforeEach
    void setUp() {
        new Price().get();
    }

    @Test
    void first() {
        check(1);
    }

    @Test
    void second() {
        check(2);
    }

    void check(int value) {}
}
"""

BOTH = ["PriceTest.first", "PriceTest.second"]


class TraceTest(unittest.TestCase):
    def selected_for(self, name, old, new):
        project = make_project(self, {"Price.java": PRICE, "PriceTest.java": PRICE_TEST})
        self.result = analyse(project, make_diff(name, old, new))
        return self.result["tests"]

    def test_queue_walks_to_callers_and_survives_a_loop(self):
        graph = nx.DiGraph([("a", "b"), ("b", "c"), ("c", "a"), ("x", "y")])
        self.assertEqual({"c": None, "b": "c", "a": "b"}, trace(graph, {"c"}))

    def test_changed_code_without_a_test_is_reported(self):
        unused = PRICE.replace("    int get()", "    int unused() {\n        return 0;\n    }\n\n    int get()")
        project = make_project(self, {"Price.java": unused, "PriceTest.java": PRICE_TEST})
        diff = make_diff("Price.java", unused, unused.replace("return 0", "return 9"))
        self.assertEqual(["Price.unused"], analyse(project, diff)["uncovered"])

    def test_picture_links_changed_code_to_the_test_class(self):
        self.selected_for("Price.java", PRICE, PRICE.replace("return 1", "return 2"))
        self.assertEqual([], self.result["uncovered"])
        self.assertEqual([{"name": "PriceTest", "count": 2}], self.result["ripple"]["test_classes"])
        self.assertEqual([("Price.get", "PriceTest")], self.result["ripple"]["arrows"])

    def test_edited_test_method_is_selected(self):
        new = PRICE_TEST.replace("check(2)", "check(3)")
        self.assertEqual(["PriceTest.second"], self.selected_for("PriceTest.java", PRICE_TEST, new))
        self.assertEqual(["PriceTest.second"], self.result["changed"])

    def test_change_reaching_before_each_selects_the_whole_class(self):
        new = PRICE.replace("return 1", "return 2")
        self.assertEqual(BOTH, self.selected_for("Price.java", PRICE, new))

    def test_edited_field_selects_the_whole_class(self):
        new = PRICE_TEST.replace("expected = 1", "expected = 2")
        self.assertEqual(BOTH, self.selected_for("PriceTest.java", PRICE_TEST, new))

    def test_field_that_calls_changed_code_selects_the_whole_class(self):
        price = "class Price {\n    static int get() {\n        return 1;\n    }\n}\n"
        test = PRICE_TEST.replace("expected = 1", "expected = Price.get()").replace("        new Price().get();\n", "")
        project = make_project(self, {"Price.java": price, "PriceTest.java": test})
        diff = make_diff("Price.java", price, price.replace("return 1", "return 2"))
        self.assertEqual(BOTH, analyse(project, diff)["tests"])


if __name__ == "__main__":
    unittest.main()
