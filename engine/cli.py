"""Command-line tool: python -m engine.cli <java project> <diff file>"""
import argparse
import sys
from pathlib import Path

from engine.diff import changed_methods, files_not_checked
from engine.graph import build_graph
from engine.parse import parse_project
from engine.trace import select_tests, trace


def analyse(project, diff_text):
    classes = parse_project(project)
    changed = changed_methods(diff_text, classes, project)
    reached = trace(build_graph(classes), changed)
    methods = {m["name"]: m for c in classes.values() for m in c["methods"]}
    # Tests are listed separately, and "<fields>" is not a real method.
    ordinary = {name for name, m in methods.items() if not m["test"] and not name.endswith(".<fields>")}
    return {
        "not_checked": files_not_checked(diff_text, classes),
        "changed": sorted(name for name in changed if not name.endswith(".<fields>")),
        "affected": {name: chain(name, reached) for name in sorted(reached.keys() & ordinary - changed)},
        "tests": select_tests(classes, reached),
        "total_tests": sum(m["test"] for m in methods.values()),
    }


def chain(name, reached):
    """The path of calls from an affected method down to a changed one."""
    path = [name]
    while reached[path[-1]] is not None:
        path.append(reached[path[-1]])
    return path


def report(result):
    lines = []
    if result["not_checked"]:
        lines += ["WARNING: these files were not checked, because they are not in this project:"]
        lines += [f"  {path}" for path in result["not_checked"]]
        lines += [""]
    lines += ["Changed methods:"]
    lines += [f"  {name}" for name in result["changed"]] or ["  none"]
    lines += ["", "Affected methods (who calls what):"]
    lines += [f"  {' -> '.join(path)}" for path in result["affected"].values()] or ["  none"]
    lines += ["", f"Tests to run ({len(result['tests'])} of {result['total_tests']}):"]
    lines += [f"  {name}" for name in result["tests"]] or ["  none"]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(prog="python -m engine.cli",
                                     description="Show what a change could break and which tests to run.")
    parser.add_argument("project", help="folder of the Java project (the one with src/)")
    parser.add_argument("diff", help="file holding a Git diff that is not applied yet")
    args = parser.parse_args()
    if not Path(args.project, "src").is_dir():
        sys.exit(f"Error: no src/ folder in {args.project}")
    try:
        print(report(analyse(args.project, Path(args.diff).read_text())))
    except (OSError, ValueError) as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
