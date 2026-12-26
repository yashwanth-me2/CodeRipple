# CodeRipple

One small change can ripple through the whole code. CodeRipple shows where it goes and which tests to run.

It takes a code change in a Java project and shows what the change could break.

## Status
Early work. There is a demo app to analyse (a small shop that prices an order), a command-line tool, a web page that draws how a change spreads, and a short explanation in English or Japanese.

## Run the demo app's tests
You need Java 21 or newer, and Maven.

```bash
mvn -f demo-app/pom.xml test
```

## Run CodeRipple
You need Python 3.12. Set it up once. If `python3.12` is not found on a Mac with Homebrew, use `/opt/homebrew/opt/python@3.12/bin/python3.12` in the first command.

```bash
python3.12 -m venv .venv
```

```bash
.venv/bin/pip install -r engine/requirements.txt
```

Then give it a Java project and a Git diff. This sample lowers the tax rate in the demo app:

```bash
.venv/bin/python -m engine.cli demo-app engine/samples/tax.diff
```

The diff must **not be applied yet**: CodeRipple reads the code as it is now and answers "what would this change break?".

## Run the web page
You also need Node 22 or newer. After the Python setup above, run these once:

```bash
.venv/bin/pip install -r api/requirements.txt
```

```bash
npm --prefix web install
```

```bash
npm --prefix web run build
```

Start the server, then open http://127.0.0.1:8000 in a browser. Press Ctrl+C to stop it.

```bash
.venv/bin/python -m uvicorn api.main:app
```

The page has three sample changes, or you can paste your own diff of the demo app. In the picture, red is the changed code, orange is code that calls it, and green is test classes with the number of tests to run.

To run the tests for the engine and API (after installing both), and for the page:

```bash
.venv/bin/python -m unittest
```

```bash
npm --prefix web test
```

## Explanations (optional)
The web page has an **Explain** button, and the command line has `--explain en` or `--explain ja`. Without any setup you get a basic summary.

For summaries written by Gemini, copy `.env.example` to `.env` and put your key from [Google AI Studio](https://aistudio.google.com/apikey) after `AI_API_KEY=`. Git ignores `.env`.

- The AI only describes the result. The tests are always chosen from the graph.
- Only method and test names and their counts are sent, never the diff you pasted. On the free tier Google may use what is sent to improve its products, so think before using this on private code.
- If the free limit runs out or the call fails, the basic summary is shown.
- AI text can be wrong. The lists under it are the real result.

## What it misses
- Calls made through reflection.
- Interfaces and inheritance.
- Overloaded methods are treated as one.
- Brand-new files in a diff (it warns that they were not checked).
- Two classes with the same name in different packages: only one is read.
- A constant used directly by another class.
- Method references, such as `Cart::subtotal`.
- Nested classes, records and enums.
- Only tests marked `@Test` are found.

The plan for the whole project is in [PROJECT_BRIEF.md](PROJECT_BRIEF.md).
