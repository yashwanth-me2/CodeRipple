"""Insert bugs into the demo app and measure how well each method picks tests.

Run: .venv/bin/python -m evaluation.run
"""
import difflib
import hashlib
import json
import os
import shutil
import signal
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

import httpx

from engine.cli import analyse
from engine.explain import DEFAULT_MODEL, ask_gemini, choose_tests_prompt, read_settings
from evaluation.bugs import make_bugs

ROOT = Path(__file__).parents[1]
DEMO_APP = ROOT / "demo-app"
HERE = ROOT / "evaluation"
ANSWERS = HERE / "gemini_answers.json"
TIME_LIMIT = 60  # seconds for one test run; a bug can cause an endless loop
PAUSE = 6        # seconds between Gemini calls, to stay within the free limit
METHODS = ["CodeRipple", "Name rule", "Gemini", "Run all tests"]


def run_limited(command, limit):
    """Run a command. Return (exit code, output), or None if it took too long."""
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, start_new_session=True)
    try:
        output, _ = process.communicate(timeout=limit)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)  # also stops the processes Maven started
        process.communicate()
        return None
    return process.returncode, output


def run_tests(project):
    """Return (status, all tests run, failed tests)."""
    finished = run_limited(["mvn", "-B", "-f", str(project / "pom.xml"), "test"], TIME_LIMIT)
    if finished is None:
        return "took too long", [], []
    code, output = finished
    if "COMPILATION ERROR" in output:
        return "did not compile", [], []
    tests, failed = [], []
    for report in sorted(project.glob("target/surefire-reports/TEST-*.xml")):
        for case in ET.parse(report).getroot().iter("testcase"):
            name = f"{case.get('classname').split('.')[-1]}.{case.get('name')}"
            tests.append(name)
            if case.find("failure") is not None or case.find("error") is not None:
                failed.append(name)
    if not tests or (code != 0 and not failed):
        raise RuntimeError("Maven failed for another reason:\n" + output[-2000:])
    return "ran", sorted(tests), sorted(failed)


def copy_app(folder):
    return Path(shutil.copytree(DEMO_APP, Path(folder, "demo-app"),
                                ignore=shutil.ignore_patterns("target")))


def make_diff(bug):
    path = "demo-app/" + bug["file"]
    old = (DEMO_APP / bug["file"]).read_text()
    return "".join(difflib.unified_diff(old.splitlines(True), bug["code"].splitlines(True),
                                        "a/" + path, "b/" + path))


def name_rule(bug, all_tests):
    """Baseline: run the test class named after the changed class."""
    return [test for test in all_tests if test.startswith(bug["class"] + "Test.")]


def read_reply(reply, all_tests):
    """Return (tests named that exist, names that do not), or None if unreadable."""
    try:
        names = json.loads(reply[reply.index("["):reply.rindex("]") + 1])
        if not all(isinstance(name, str) for name in names):
            return None
    except ValueError:
        return None
    return sorted(set(names) & set(all_tests)), sorted(set(names) - set(all_tests))


def ask_about(bugs):
    """Return {bug id: {"model", "date", "reply"}}. Saved answers are not asked again."""
    settings = read_settings()
    key, model = settings.get("AI_API_KEY"), settings.get("AI_MODEL") or DEFAULT_MODEL
    files = {p.relative_to(ROOT).as_posix(): p.read_text() for p in sorted(DEMO_APP.glob("src/**/*.java"))}
    saved = json.loads(ANSWERS.read_text()) if ANSWERS.is_file() else {}
    answers, stopped = {}, not key
    for bug in bugs:
        prompt = choose_tests_prompt(files, make_diff(bug))
        question = hashlib.sha256((model + prompt).encode()).hexdigest()
        if question not in saved and not stopped:
            reply = ask_with_retries(prompt, key, model)
            stopped = reply is None
            if reply is not None:
                saved[question] = {"model": model, "date": str(date.today()), "reply": reply}
                ANSWERS.write_text(json.dumps(saved, indent=1) + "\n")
                print(f"  Gemini answered bug {bug['id']}")
                time.sleep(PAUSE)
        if question in saved:
            answers[bug["id"]] = saved[question]
    return answers


def ask_with_retries(prompt, key, model):
    for attempt in range(4):
        try:
            return ask_gemini(prompt, key, model, timeout=60)
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as error:
            print(f"  Gemini call failed ({type(error).__name__}), attempt {attempt + 1} of 4")
            time.sleep(60)
    return None


def scores(rows, method, total_tests):
    """The three measures for one method, over the given bugs."""
    caught = sum(bool(set(row["picked"][method]) & set(row["failed"])) for row in rows)
    found = sum(len(set(row["picked"][method]) & set(row["failed"])) for row in rows)
    failed = sum(len(row["failed"]) for row in rows)
    skipped = sum(total_tests - len(row["picked"][method]) for row in rows)
    return {"caught": caught, "bugs": len(rows), "found": found, "failed": failed,
            "skipped_percent": round(100 * skipped / (total_tests * len(rows)), 1) if rows else 0.0}


def main():
    with tempfile.TemporaryDirectory() as folder:
        status, all_tests, failed = run_tests(copy_app(folder))
    if status != "ran" or failed:
        raise SystemExit("The demo app's tests must all pass before bugs are inserted.")

    rows = []
    for bug in make_bugs(DEMO_APP):
        with tempfile.TemporaryDirectory() as folder:
            app = copy_app(folder)
            (app / bug["file"]).write_text(bug["code"])
            status, _, failed = run_tests(app)
        if status == "ran" and not failed:
            status = "no test noticed"
        print(f"bug {bug['id']}: {status}, {len(failed)} failed")
        rows.append({**bug, "status": status, "failed": failed})

    counted = [row for row in rows if row["status"] == "ran"]
    answers = ask_about(counted)
    for row in counted:
        answer = answers.get(row["id"])
        reply = read_reply(answer["reply"], all_tests) if answer else None
        if reply is None:
            row["status"] = "no Gemini answer"
            continue
        row["picked"] = {
            "CodeRipple": analyse(DEMO_APP, make_diff(row))["tests"],
            "Name rule": name_rule(row, all_tests),
            "Gemini": reply[0],
            "Run all tests": all_tests,
        }
        row["invented"] = reply[1]

    for row in rows:
        del row["code"]
    used = [row for row in rows if row["status"] == "ran"]
    results = {
        "total_tests": len(all_tests),
        "gemini": sorted({f"{a['model']} on {a['date']}" for a in answers.values()}),
        "bugs_made": len(rows),
        "bugs_used": len(used),
        "scores": {method: scores(used, method, len(all_tests)) for method in METHODS},
        "bugs": rows,
    }
    (HERE / "results.json").write_text(json.dumps(results, indent=1) + "\n")
    (HERE / "results.md").write_text(report(results))
    print(f"\n{report(results)}")


def report(results):
    used = [row for row in results["bugs"] if row["status"] == "ran"]
    total = results["total_tests"]
    lines = [
        "# Evaluation results",
        "",
        "Written by `evaluation/run.py`. Do not edit by hand.",
        "",
        f"Bugs made by fixed rules: {results['bugs_made']}. **Every number in this table is calculated "
        f"on the same {results['bugs_used']} bugs**: those that compile, finish within {TIME_LIMIT} "
        "seconds, make at least one test fail and have a Gemini answer.",
        "",
        "| Method | Bugs caught | Failing tests found | Tests skipped |",
        "|---|---|---|---|",
    ]
    for method, s in results["scores"].items():
        lines.append(f"| {method} | {s['caught']} of {s['bugs']} | {s['found']} of {s['failed']} "
                     f"| {s['skipped_percent']}% |")

    lines += ["", "## Bugs not in the table", ""]
    for reason in ("did not compile", "took too long", "no test noticed", "no Gemini answer"):
        ids = [row for row in results["bugs"] if row["status"] == reason]
        lines.append(f"- **{reason[0].upper() + reason[1:]}: {len(ids)}**"
                     + "".join(f"\n  - bug {r['id']}, {r['class']} line {r['line']}: {change(r)}" for r in ids))

    lines += ["", "## What each method missed", ""]
    for method in results["scores"]:
        misses = [(row, sorted(set(row["failed"]) - set(row["picked"][method]))) for row in used]
        misses = [(row, tests) for row, tests in misses if tests]
        lines.append(f"- **{method}:** " + ("nothing" if not misses else f"tests of {len(misses)} bugs"))
        lines += [f"  - bug {row['id']} ({change(row)}): {', '.join(tests)}" for row, tests in misses]

    invented = [name for row in used for name in row["invented"]]
    lines += [
        "",
        f"Test names Gemini made up (ignored): {len(invented)}"
        + (f" ({', '.join(invented)})" if invented else ""),
        "",
        "## Every bug used",
        "",
        f"Tests picked out of {total}.",
        "",
        "| Bug | Class | Change | Failed | CodeRipple | Name rule | Gemini |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in used:
        picked = row["picked"]
        lines.append(f"| {row['id']} | {row['class']} | {change(row)} | {len(row['failed'])} "
                     f"| {len(picked['CodeRipple'])} | {len(picked['Name rule'])} | {len(picked['Gemini'])} |")

    lines += [
        "",
        "## Read this before quoting the numbers",
        "",
        "- The demo app is tiny and simple. These results may not hold for a large system.",
        "- Each bug is one small change in one place. Real changes are often bigger.",
        f"- Gemini means one small model on one date ({', '.join(results['gemini']) or 'no answers'}), "
        "asked once per bug. Another model, prompt or day could give other answers.",
        "- Picking more tests makes a miss less likely, so read \"found\" together with \"skipped\".",
    ]
    return "\n".join(lines) + "\n"


def change(row):
    after = f"`{row['after']}`" if row["after"] else "line deleted"
    return f"`{row['before']}` → {after}".replace("|", "\\|")


if __name__ == "__main__":
    main()
