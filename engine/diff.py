"""Read a Git diff and find the methods that it changes.

The diff must not be applied yet: its old line numbers point into the code on disk.
"""
import re
from pathlib import Path

HUNK_HEADER = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+\d+(?:,(\d+))? @@")


def changed_methods(diff_text, classes, root):
    changed = set()
    for path, hunks in read_diff(diff_text).items():
        in_file = [c for c in classes.values() if path == c["file"] or path.endswith("/" + c["file"])]
        if not in_file:
            continue  # not a Java file of this project, or a brand-new file
        code = Path(root, in_file[0]["file"]).read_text().splitlines()
        for start, lines in hunks:
            for kind, number in changed_lines(start, lines, code, path):
                for cls in in_file:
                    changed |= methods_at(cls, kind, number)
    return changed


def read_diff(diff_text):
    """Return {old file path: [(first old line, lines of the hunk)]}."""
    files, path, found_hunk = {}, None, False
    lines = iter(diff_text.splitlines())
    for line in lines:
        if line.startswith("--- "):
            path = line[4:].split("\t")[0].removeprefix("a/")
        header = HUNK_HEADER.match(line)
        if not header or path is None:
            continue
        found_hunk = True
        start, old_left, new_left = (int(n) if n is not None else 1 for n in header.groups())
        # A hunk that only adds lines names the line *before* the new ones.
        if old_left == 0:
            start += 1
        hunk = []
        while old_left > 0 or new_left > 0:
            body = next(lines, None)
            if body is None:
                raise ValueError("The diff is cut off in the middle of a change.")
            if body.startswith("\\"):
                continue
            hunk.append(body or " ")
            old_left -= not body.startswith("+")
            new_left -= not body.startswith("-")
        files.setdefault(path, []).append((start, hunk))
    if not found_hunk:
        raise ValueError("This is not a Git diff: it has no changes in it.")
    return files


def changed_lines(number, hunk, code, path):
    """Yield ("removed" or "added", old line number) for each change in a hunk."""
    previous = " "
    for line in hunk:
        tag, content = line[0], line[1:]
        if tag == "+":
            # Lines that replace removed ones are already covered by the removal.
            if previous == " ":
                yield "added", number
        else:
            if number > len(code) or code[number - 1].rstrip() != content.rstrip():
                raise ValueError(f"The diff does not match the code in {path}. "
                                 "Give a diff that is not applied yet.")
            if tag == "-":
                yield "removed", number
            number += 1
            previous = tag


def methods_at(cls, kind, number):
    # An added line sits just before old line `number`, so it is inside a block
    # only if that block started on an earlier line.
    def inside(block):
        first = block["start"] + (1 if kind == "added" else 0)
        return first <= number <= block["end"]

    hit = {m["name"] for m in cls["methods"] if inside(m)}
    if not hit and inside(cls):
        # A field or other class-level change can affect any method of the class.
        hit = {m["name"] for m in cls["methods"]}
    return hit
