# CodeRipple

One small change can ripple through the whole code. CodeRipple shows where it goes and which tests to run.

It takes a code change in a Java project and shows what the change could break.

## Status
Early work. There is a demo app to analyse (a small shop that prices an order) and a command-line tool that reads a change and lists the tests to run. There is no web page or AI explanation yet.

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

To run CodeRipple's own tests:

```bash
.venv/bin/python -m unittest discover -s engine/tests -t .
```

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
