"""End to end: the sample change on the real demo app."""
import subprocess
import sys
import unittest
from pathlib import Path

from engine.cli import analyse

ROOT = Path(__file__).parents[2]
SAMPLE = ROOT / "engine" / "samples" / "tax.diff"


class SampleTest(unittest.TestCase):
    def test_tax_change_selects_the_tests_that_use_tax(self):
        result = analyse(ROOT / "demo-app", SAMPLE.read_text())
        self.assertEqual(["TaxService.taxFor"], result["changed"])
        self.assertEqual(["OrderService.placeOrder", "PriceCalculator.calculate"], list(result["affected"]))
        self.assertEqual(10, len(result["tests"]))
        self.assertEqual(21, result["total_tests"])

    def test_command_line_prints_the_result(self):
        run = subprocess.run([sys.executable, "-m", "engine.cli", "demo-app", str(SAMPLE)],
                             cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(0, run.returncode, run.stderr)
        self.assertIn("Tests to run (10 of 21):", run.stdout)


if __name__ == "__main__":
    unittest.main()
