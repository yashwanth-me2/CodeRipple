"""Check what CodeRipple is said to miss, on tiny Java examples.

Each example has one test that depends on the changed line, but only through
something the engine does not follow. Java is not run; only the engine is.

Run: .venv/bin/python -m evaluation.limits
"""
import difflib
import tempfile
from pathlib import Path

from engine.cli import analyse

TEST = """class BillTest {
    @Test
    void total() {
        assertEquals(10, new Bill().total(100));
    }
}
"""

TAX = """class Tax {
    int apply(int amount) {
        return amount / 10;
    }
}
"""

# name: (files, file to change, old text, new text)
CASES = {
    "A call through an interface": ({
        "Rule.java": "interface Rule {\n    int apply(int amount);\n}\n",
        "Tax.java": TAX.replace("class Tax", "class Tax implements Rule"),
        "Bill.java": """class Bill {
    private final Rule rule = new Tax();

    int total(int amount) {
        return rule.apply(amount);
    }
}
""",
    }, "Tax.java", "/ 10", "/ 5"),
    "A call made by reflection": ({
        "Tax.java": TAX,
        "Bill.java": """class Bill {
    int total(int amount) throws Exception {
        return (int) Tax.class.getDeclaredMethod("apply", int.class).invoke(new Tax(), amount);
    }
}
""",
    }, "Tax.java", "/ 10", "/ 5"),
    "A constant used by another class": ({
        "Rates.java": "class Rates {\n    static final int PERCENT = 10;\n}\n",
        "Bill.java": """class Bill {
    int total(int amount) {
        return amount * Rates.PERCENT / 100;
    }
}
""",
    }, "Rates.java", "= 10", "= 20"),
    "A method reference": ({
        "Tax.java": TAX.replace("int apply", "static int apply"),
        "Bill.java": """class Bill {
    int total(int amount) {
        IntUnaryOperator tax = Tax::apply;
        return tax.applyAsInt(amount);
    }
}
""",
    }, "Tax.java", "/ 10", "/ 5"),
}


def is_missed(files, changed_file, old, new):
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder, "src")
        source.mkdir()
        for name, code in {**files, "BillTest.java": TEST}.items():
            (source / name).write_text(code)
        before = files[changed_file]
        diff = "\n".join(difflib.unified_diff(
            before.splitlines(), before.replace(old, new).splitlines(),
            f"a/src/{changed_file}", f"b/src/{changed_file}", lineterm="")) + "\n"
        return "BillTest.total" not in analyse(folder, diff)["tests"]


def main():
    for name, case in CASES.items():
        print(f"{'MISSED' if is_missed(*case) else 'found'}: {name}")


if __name__ == "__main__":
    main()
