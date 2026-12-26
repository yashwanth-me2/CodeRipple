# Recommendations

## How to use it today
- Use it to get **early feedback**: run the picked tests first, then the full suite before release. It should not replace the full suite yet.
- When it reports that no test covers a change, write one.

## What to improve next
In the order we would do it:

| Step | Why |
|---|---|
| 1. Follow interfaces and inheritance | Common in real Java, and missed today |
| 2. Trace constants and fields used by other classes | Also missed today |
| 3. Read packages, nested classes, records and enums | Needed for larger projects |
| 4. Try it on a real open-source project and measure again | The demo app is too small to prove much |
| 5. Record which lines each test runs (test coverage) | Could drop some extra tests when a change is inside one branch |
| 6. Support PHP | The same steps apply; only the parser would change |

## Trying it on your own code
1. Start with one small Java project that keeps its code under `src/`.
2. For some weeks, run CodeRipple **alongside** the full test suite without skipping anything.
3. Count how often a failing test was not picked.
4. Start skipping tests only if that number is acceptable to the team.

## About the AI part
- Keep the graph in charge of choosing tests: the same input gives the same answer, and each choice can be traced to a chain of calls.
- Gemini skipped far more tests in our experiment, so a useful next study is to run the graph's picks in an order suggested by AI: likely failures first, nothing left out.
- For private code, do not use the free tier, or run without a key.
