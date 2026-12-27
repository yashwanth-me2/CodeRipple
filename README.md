# CodeRipple

**Try it live: https://coderipple-rc05.onrender.com** (the first load can take about a minute, because the free server sleeps when nobody is using it).

One small change can ripple through the whole code. CodeRipple shows where it goes and which tests to run.

## The problem
When you change an application, it is easy to overlook a part that depends on the changed code. That part then goes untested. Running every test every time is safe but can be slow.

## What it does
Give CodeRipple a change to a Java project, as a Git diff. It shows the methods that changed, the methods that could be affected, and the tests that reach them.

![The web page: arrows from the changed method to affected methods and test classes](docs/screenshot.jpg)

## How it works
1. **Parse:** read the Java files and list classes, methods and tests (tree-sitter).
2. **Graph:** record which method calls which (NetworkX).
3. **Diff:** find the methods the change touches.
4. **Trace:** follow the calls backwards, one step at a time (breadth-first search), to reach affected methods and tests.
5. **Explain (optional):** Gemini puts the result into a few sentences, in English or Japanese.

The graph chooses the tests, never the AI, so the same change always gives the same tests and no API key is needed.

This repository includes a small demo project to try it on: a Java shop that prices an order, with 21 tests.

## Set up
You need Python 3.12, Node 22 or newer, Java 21 or newer, and Maven. If `python3.12` is not found on a Mac with Homebrew, use `/opt/homebrew/opt/python@3.12/bin/python3.12` in the first command.

```bash
python3.12 -m venv .venv
```

```bash
.venv/bin/pip install -r engine/requirements.txt -r api/requirements.txt
```

```bash
npm --prefix web install
```

```bash
npm --prefix web run build
```

## Run the web page
Start the server, then open http://127.0.0.1:8000. Press Ctrl+C to stop it.

```bash
.venv/bin/python -m uvicorn api.main:app
```

Choose a sample change or paste your own diff of the demo app. Red is changed code, orange is code that calls it, and green is test classes with the number of tests to run.

## Run with Docker or deploy
The `Dockerfile` builds the page and runs the server. The image needs no Java or Maven, because the app only reads the Java files.

```bash
docker build -t coderipple .
```

```bash
docker run --rm -p 8000:10000 coderipple
```

Then open http://127.0.0.1:8000. To put it online, create a Docker web service from this repository on a host such as [Render](https://render.com). The server listens on the `PORT` the host gives it. For Gemini summaries, set `AI_API_KEY` in the host's environment settings, never in a file in the repository.

## Use the command line
```bash
.venv/bin/python -m engine.cli demo-app engine/samples/tax.diff
```

Replace `demo-app` with the folder of a Java project (the one containing `src/`) and the sample with your own diff. The diff must **not be applied yet**: CodeRipple reads the code as it is now and answers "what would this change break?". It has only been tried on the demo app.

## Explanations (optional)
The web page has an **Explain** button, and the command line has `--explain en` or `--explain ja`. Without any setup you get a basic summary.

For summaries written by Gemini, copy `.env.example` to `.env` and put your key from [Google AI Studio](https://aistudio.google.com/apikey) after `AI_API_KEY=`. Git ignores `.env`.

- Only method and test names and their counts are sent, never the diff you pasted. On the free tier Google may use what is sent to improve its products, so think before using this on private code.
- If the free limit runs out or the call fails, the basic summary is shown.
- AI text can be wrong. The lists under it are the real result.

## How well does it work?
`evaluation/run.py` puts 21 small bugs into the demo app, one at a time, using fixed rules, and runs every test. It then checks which failing tests each method had picked:

| Method | Bugs caught | Failing tests found | Tests skipped |
|---|---|---|---|
| CodeRipple | 21 of 21 | 72 of 72 | 56.0% |
| Name rule | 21 of 21 | 34 of 72 | 82.5% |
| Gemini | 21 of 21 | 65 of 72 | 81.6% |
| Run all tests | 21 of 21 | 72 of 72 | 0.0% |

CodeRipple found every failing test, but it picked many tests that did not fail. Gemini skipped more tests and missed some. The demo app is tiny, so these numbers may not hold for a large system. See the [evaluation report](docs/evaluation-report.md).

## Run the tests
For the engine, API and evaluation:

```bash
.venv/bin/python -m unittest
```

For the web page:

```bash
npm --prefix web test
```

For the demo app:

```bash
mvn -f demo-app/pom.xml test
```

## What it misses
- Calls made through reflection.
- Calls through interfaces and inheritance.
- A constant used directly by another class.
- Method references, such as `Cart::subtotal`.
- Overloaded methods are treated as one.
- Brand-new files in a diff (it warns that they were not checked).
- Two classes with the same name in different packages: only one is read.
- Nested classes, records and enums.
- Only tests marked `@Test` are found.

## Folders
| Folder | What's inside |
|---|---|
| `engine/` | the analysis and command-line tool |
| `api/` | the web API (FastAPI) |
| `web/` | the web page (React) |
| `demo-app/` | the Java shop and its tests |
| `evaluation/` | the bug-insertion scripts and results |
| `docs/` | report, recommendations, slides and demo script |

## More
- [Evaluation report](docs/evaluation-report.md)
- [Recommendations](docs/recommendations.md)
- [Presentation](docs/presentation.pptx)
- [Demo script](docs/demo-script.md)
