# Evaluation report

## Question
When code changes, does CodeRipple pick the tests that would really fail, and how many tests does it save?

## Method
1. Fixed rules make small bugs in the demo app: swap an operator (`>=` to `>`, `+` to `-`), add 1 to a number, flip `true`/`false`, or delete a method call. Every place a rule matches becomes one bug, so none was picked by hand.
2. Each bug is put into a fresh copy of the app and all 21 tests are run.
3. Each method picks tests for the same change. We compare its picks with the tests that failed.

| Method | How it picks |
|---|---|
| CodeRipple | follows the call graph |
| Name rule | a change in `TaxService` runs `TaxServiceTest` |
| Gemini | reads the diff and all the code, and is asked for every test that could fail |
| Run all tests | picks everything |

Gemini's question was written and committed before the full run and was not changed afterwards. It was `gemini-3.5-flash-lite` on 2026-12-26, asked once per bug.

## Results
All numbers are calculated on the same 21 bugs. All of them compiled, finished in time, made at least one test fail and got an answer from Gemini.

| Method | Bugs caught | Failing tests found | Tests skipped |
|---|---|---|---|
| CodeRipple | 21 of 21 | 72 of 72 | 56.0% |
| Name rule | 21 of 21 | 34 of 72 | 82.5% |
| Gemini | 21 of 21 | 65 of 72 | 81.6% |
| Run all tests | 21 of 21 | 72 of 72 | 0.0% |

- **Bugs caught:** at least one failing test was picked.
- **Failing tests found:** how many of all the failures were picked.
- **Tests skipped:** how much of the test suite did not need to run.

The full list, bug by bug, is in [results.md](../evaluation/results.md).

## What this shows
- **CodeRipple missed no failing test,** but skipped the fewest tests of the three selective methods.
- **Gemini skipped many more tests** and still caught every bug, but missed some failing tests.
- **The name rule is not enough.** It caught every bug, yet missed more than half of the failing tests, mostly in classes that use the changed class.
- **"Bugs caught" does not separate the methods** on this app, so look at the other two columns.

## Why CodeRipple picks too much
It knows which method calls which, not which values reach which line. For example, changing the discount limit from 10000 to 10001 made 1 test fail. CodeRipple picked 11 tests, because all of them lead to the discount method. Gemini picked 1.

## What is missed
No failing test was missed in this experiment, but the bugs never touched the tool's blind spots. Small examples in `evaluation/limits.py` confirm that it misses calls through interfaces or reflection, method references, and a constant used by another class.

## Limits of these numbers
- The demo app is tiny and simple. The results may not hold for a large system.
- Each bug is one small change in one place. Real changes are often bigger.
- The rules found nothing to change in `OrderService`, `Product` or `Receipt`.
- Gemini is one small model, asked once. Another model, question or day could answer differently.
- The same person wrote the app, the tool and the evaluation.

## Run it again
```bash
.venv/bin/python -m evaluation.run
```

It needs Maven. Gemini's answers are saved in `evaluation/gemini_answers.json` and are reused while the question stays the same.
