"""The result tables in the documents and slides must match results.json."""
import json
import unittest
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).parents[2]
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"  # PowerPoint's XML names


def expected_rows():
    scores = json.loads((ROOT / "evaluation" / "results.json").read_text())["scores"]
    return [[method, f"{s['caught']} of {s['bugs']}", f"{s['found']} of {s['failed']}",
             f"{s['skipped_percent']}%"] for method, s in scores.items()]


def slide_table_rows(path):
    with zipfile.ZipFile(path) as deck:
        for name in deck.namelist():
            if name.startswith("ppt/slides/slide") and name.endswith(".xml"):
                for row in ET.fromstring(deck.read(name)).iter(f"{A}tr"):
                    yield ["".join(t.text or "" for t in cell.iter(f"{A}t")) for cell in row.findall(f"{A}tc")]


class DocsTest(unittest.TestCase):
    def test_markdown_tables_match_the_results(self):
        for name in ("README.md", "docs/evaluation-report.md"):
            text = (ROOT / name).read_text()
            for row in expected_rows():
                self.assertIn("| " + " | ".join(row) + " |", text, name)

    def test_slide_table_matches_the_results(self):
        rows = list(slide_table_rows(ROOT / "docs" / "presentation.pptx"))
        self.assertEqual(expected_rows(), rows[1:])  # the first row is the heading


if __name__ == "__main__":
    unittest.main()
