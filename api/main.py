"""The web API. It also serves the built web page.

Run: .venv/bin/python -m uvicorn api.main:app
"""
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from engine.cli import analyse
from engine.explain import explain

ROOT = Path(__file__).parents[1]
DEMO_APP = ROOT / "demo-app"
PAGE = ROOT / "web" / "dist"
MAX_DIFF = 20_000  # characters; far more than a sensible change to the demo app

SAMPLES = {
    "Lower the tax rate": "tax.diff",
    "Change the discount limit": "discount.diff",
    "Raise the shipping fee": "shipping.diff",
}

app = FastAPI(title="CodeRipple")


class Change(BaseModel):
    diff: str


class Question(Change):
    language: Literal["en", "ja"] = "en"


@app.get("/api/samples")
def samples():
    return [{"name": name, "diff": (ROOT / "engine" / "samples" / file).read_text()}
            for name, file in SAMPLES.items()]


@app.post("/api/analyse")
def analyse_change(change: Change):
    return checked_analysis(change.diff)


@app.post("/api/explain")
def explain_change(question: Question):
    # The result is worked out again here, so visitors cannot send Gemini their own words.
    return explain(checked_analysis(question.diff), question.language)


def checked_analysis(diff):
    # The text is only parsed, never run or applied.
    if len(diff) > MAX_DIFF:
        raise HTTPException(400, f"The diff is too long. The limit is {MAX_DIFF:,} characters.")
    try:
        return analyse(DEMO_APP, diff)
    except ValueError as error:
        raise HTTPException(400, str(error))


# Added last, so that it does not hide the /api routes.
if PAGE.is_dir():
    app.mount("/", StaticFiles(directory=PAGE, html=True))
