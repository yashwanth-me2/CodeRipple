"""Command-line tool: python -m engine.cli <java project> <diff file> [--explain en|ja]"""
import argparse
import sys
from pathlib import Path

from engine.diff import changed_methods, files_not_checked
from engine.explain import LANGUAGES, explain
from engine.graph import build_graph
from engine.parse import parse_project
from engine.trace import select_tests, trace


def analyse(project, diff_text):
    classes = parse_project(project)
    changed = changed_methods(diff_text, classes, project)
    graph = build_graph(classes)
    reached = trace(graph, changed)
    methods = {m["name"]: m for c in classes.values() for m in c["methods"]}
    # Tests are listed separately, and "<fields>" is not a real method.
    ordinary = {name for name, m in methods.items() if not m["test"] and not name.endswith(".<fields>")}
    tests = select_tests(classes, reached)
    return {
        "not_checked": files_not_checked(diff_text, classes),
        "changed": sorted(name for name in changed if not name.endswith(".<fields>")),
        "affected": {name: chain(name, reached) for name in sorted(reached.keys() & ordinary - changed)},
        "tests": tests,
        "total_tests": sum(m["test"] for m in methods.values()),
        "uncovered": uncovered(classes, graph, changed),
        "ripple": ripple(classes, reached, tests),
    }


def production_classes(classes):
    """The classes that are not test classes."""
    return [c for c in classes.values() if not any(m["test"] for m in c["methods"])]


def uncovered(classes, graph, changed):
    """Changed methods that no test reaches."""
    return sorted(m["name"] for c in production_classes(classes) for m in c["methods"]
                  if m["name"] in changed and not select_tests(classes, trace(graph, {m["name"]})))


def ripple(classes, reached, tests):
    """What the picture shows. Arrows run the way a change spreads: called -> caller."""
    steps = {m["name"]: len(chain(m["name"], reached)) - 1
             for c in production_classes(classes) for m in c["methods"] if m["name"] in reached}
    arrows = {(called, m["name"]) for c in production_classes(classes) for m in c["methods"]
              if m["name"] in steps for called in m["calls"] if called in steps}
    test_classes = []
    for cls in classes.values():
        count = sum(name.startswith(cls["name"] + ".") for name in tests)
        if count:
            test_classes.append({"name": cls["name"], "count": count})
            # A test may get there through its setup or a helper, so look at the whole class.
            arrows |= {(called, cls["name"]) for m in cls["methods"] if m["name"] in reached
                       for called in m["calls"] if called in steps}
    return {
        "methods": [{"name": name, "step": step} for name, step in sorted(steps.items())],
        "test_classes": test_classes,
        "arrows": sorted(arrows),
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
    if result["uncovered"]:
        lines += ["No test covers this change. Consider adding one."]
        lines += [f"  {name}" for name in result["uncovered"]]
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
    parser.add_argument("--explain", choices=LANGUAGES, help="add a short summary in English or Japanese")
    args = parser.parse_args()
    if not Path(args.project, "src").is_dir():
        sys.exit(f"Error: no src/ folder in {args.project}")
    try:
        result = analyse(args.project, Path(args.diff).read_text())
    except (OSError, ValueError) as error:
        sys.exit(f"Error: {error}")
    print(report(result))
    if args.explain:
        answer = explain(result, args.explain)
        label = ("Written by Gemini" if answer["source"] == "gemini"
                 else f"Basic summary (no AI: {answer['reason']})")
        print(f"\n{label}:\n{answer['text']}")


if __name__ == "__main__":
    main()
