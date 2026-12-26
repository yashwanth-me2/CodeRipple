import unittest

from engine.parse import parse_project
from engine.tests.helpers import make_project

FILES = {
    "Tax.java": """class Tax {
    int taxFor(int amount) { return amount / 10; }
}
""",
    "Bill.java": """class Bill {
    private final Tax tax = new Tax();
    int total(int amount) { return amount + tax.taxFor(amount) + Math.abs(0); }
}
""",
    "BillTest.java": """class BillTest {
    @Test
    void adds() {
        Bill bill = new Bill();
        check(bill.total(10));
    }
    void check(int value) {}
}
""",
}


class ParseTest(unittest.TestCase):
    def setUp(self):
        classes = parse_project(make_project(self, FILES))
        self.methods = {m["name"]: m for c in classes.values() for m in c["methods"]}

    def test_finds_methods_and_tests(self):
        self.assertIn("Tax.taxFor", self.methods)
        self.assertTrue(self.methods["BillTest.adds"]["test"])
        self.assertFalse(self.methods["Bill.total"]["test"])

    def test_links_calls_by_type_and_ignores_java_calls(self):
        self.assertEqual({"Tax.taxFor"}, self.methods["Bill.total"]["calls"])
        self.assertEqual({"Bill.total", "BillTest.check"}, self.methods["BillTest.adds"]["calls"])

    def test_follows_chained_calls(self):
        files = dict(FILES)
        files["Shop.java"] = """class Shop {
    Bill bill() { return new Bill(); }
    int price() { return bill().total(5); }
}
"""
        classes = parse_project(make_project(self, files))
        price = classes["Shop"]["methods"][1]
        self.assertEqual({"Shop.bill", "Bill.total"}, price["calls"])


if __name__ == "__main__":
    unittest.main()
