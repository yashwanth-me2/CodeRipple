"""Build small made-up Java projects and diffs for the tests."""
import difflib
import tempfile
from pathlib import Path


def make_project(test_case, files):
    """files is {"Name.java": code}. The folder is removed after the test."""
    folder = tempfile.TemporaryDirectory()
    test_case.addCleanup(folder.cleanup)
    for name, code in files.items():
        path = Path(folder.name, "src", name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(code)
    return folder.name


def make_diff(name, old, new):
    lines = difflib.unified_diff(old.splitlines(), new.splitlines(),
                                 f"a/src/{name}", f"b/src/{name}", lineterm="")
    return "\n".join(lines) + "\n"
