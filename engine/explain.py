"""Turn a result into a short summary, with Gemini or with a basic fallback.

All the AI code is in this file. In the tool, the AI only describes the result:
the tests were already chosen from the graph. The evaluation also asks Gemini to
choose tests itself (choose_tests_prompt), to compare the two.
"""
import json
import os
from collections import Counter
from pathlib import Path

import httpx

ENV_FILE = Path(__file__).parents[1] / ".env"
SETTINGS = ("AI_PROVIDER", "AI_MODEL", "AI_API_KEY")
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
DEFAULT_MODEL = "gemini-3.5-flash-lite"
LANGUAGES = {"en": "English", "ja": "Japanese"}

# Gemini answers already received, so the free limit is not used twice for one question.
cache = {}
CACHE_SIZE = 100


def read_settings(env_file=ENV_FILE):
    """Read the AI settings from .env. Real environment variables win."""
    values = {}
    if env_file.is_file():
        for line in env_file.read_text().splitlines():
            name, equals, value = line.strip().partition("=")
            if equals and not name.startswith("#"):
                values[name.strip()] = value.strip().strip("\"'")
    values.update({name: os.environ[name] for name in SETTINGS if name in os.environ})
    return values


def explain(result, language, settings=None, post=httpx.post):
    """Return {"text", "source": "gemini" or "basic", "reason": why it is basic}."""
    settings = read_settings() if settings is None else settings

    def basic(reason):
        return {"text": basic_summary(result, language), "source": "basic", "reason": reason}

    key = settings.get("AI_API_KEY")
    if not key:
        return basic("no API key")
    if (settings.get("AI_PROVIDER") or "gemini") != "gemini":
        return basic("the only AI_PROVIDER supported is gemini")

    model = settings.get("AI_MODEL") or DEFAULT_MODEL
    prompt = build_prompt(result, language)
    if (model, prompt) not in cache:
        try:
            text = ask_gemini(prompt, key, model, post)
        except httpx.HTTPStatusError as error:
            status = error.response.status_code
            return basic("the free limit is used up" if status == 429 else f"Gemini refused (HTTP {status})")
        except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):
            return basic("Gemini could not be reached or sent an unexpected reply")
        if not text:
            return basic("Gemini sent an empty reply")
        if len(cache) >= CACHE_SIZE:
            del cache[next(iter(cache))]  # the oldest
        cache[(model, prompt)] = text
    return {"text": cache[(model, prompt)], "source": "gemini", "reason": None}


def ask_gemini(prompt, key, model, post=httpx.post, timeout=15):
    # The key goes in a header, so it never shows up in a web address or log.
    response = post(URL, headers={"x-goog-api-key": key},
                    json={"model": model, "input": prompt}, timeout=timeout)
    response.raise_for_status()
    return reply_text(response.json())


def choose_tests_prompt(files, diff):
    """The question for the evaluation. files is {path: code} of the whole project."""
    code = "\n\n".join(f"=== {path} ===\n{text}" for path, text in files.items())
    return ("Below are all the source files of a small Java project, including its JUnit tests, "
            "and then a change to it as a Git diff that is not applied yet.\n"
            "Choose every test that could fail after the change is applied.\n"
            "Reply with only a JSON array of strings, each written as ClassName.methodName, "
            "and nothing else.\n\n" + code + "\n\n=== The change ===\n" + diff)


def build_prompt(result, language):
    # Only names found in the project's own code are sent, never the diff's text.
    facts = {
        "methods_that_were_edited": result["changed"],
        "call_chains_that_could_behave_differently": [" calls ".join(p) for p in result["affected"].values()],
        "recommended_tests_per_test_class": tests_per_class(result["tests"]),
        "recommendation": f"run {len(result['tests'])} of the {result['total_tests']} in the project",
    }
    # Left out when empty, so that there is nothing to misread.
    if result["uncovered"]:
        facts["edited_methods_that_no_test_reaches"] = result["uncovered"]
    if result["not_checked"]:
        facts["warning"] = "some files in the change were not analysed"
    return (f"Explain this code change analysis in {LANGUAGES[language]}, in 3 to 4 short, simple "
            "sentences: what could be affected, and how many tests to run from which classes. "
            "Base every statement on these facts alone, and add nothing to them. "
            "Plain text, no Markdown.\n\n" + json.dumps(facts))


def tests_per_class(tests):
    return dict(Counter(name.split(".")[0] for name in tests))


def reply_text(body):
    return "".join(block["text"]
                   for step in body["steps"] if step["type"] == "model_output"
                   for block in step["content"] if block["type"] == "text").strip()


def basic_summary(result, language):
    changed, affected = result["changed"], list(result["affected"])
    classes = sorted(tests_per_class(result["tests"]))
    count, total, uncovered = len(result["tests"]), result["total_tests"], result["uncovered"]
    if language == "ja":
        join = "、".join
        lines = [f"変更されたメソッド: {join(changed)}。" if changed
                 else "このプロジェクトで変更されたメソッドは見つかりませんでした。"]
        if affected:
            lines.append(f"影響を受ける可能性があるメソッド: {join(affected)}。")
        lines.append(f"{total}件のテストのうち{count}件を実行してください" + (f"（{join(classes)}）。" if classes else "。"))
        if uncovered:
            lines.append(f"テストがない変更があります。追加を検討してください: {join(uncovered)}。")
        if result["not_checked"]:
            lines.append("差分の一部のファイルは確認されていません。")
        return "".join(lines)

    join = ", ".join
    lines = [f"Changed: {join(changed)}." if changed else "No changed method was found in this project."]
    if affected:
        lines.append(f"This could also affect {join(affected)}.")
    lines.append(f"Run {count} of {total} tests" + (f", from {join(classes)}." if classes else "."))
    if uncovered:
        lines.append(f"No test covers {join(uncovered)}. Consider adding one.")
    if result["not_checked"]:
        lines.append("Some files in the diff were not checked.")
    return " ".join(lines)
