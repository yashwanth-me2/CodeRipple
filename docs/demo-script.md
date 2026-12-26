# Demo script (about 3 minutes)

## Before you start
Start the server and open http://127.0.0.1:8000.

```bash
.venv/bin/python -m uvicorn api.main:app
```

## 1. The problem (30 seconds)
**Say:** "When you change code, something else that depends on it can break. CodeRipple shows what could be affected and which tests to run."

## 2. A change ripples (60 seconds)
**Click:** "Lower the tax rate", then "Analyse".

**Say:** "I change one number, the tax rate. Red is what I changed. Orange is code that calls it. Green is the tests to run: 10 of 21."

**Point at:** the arrows, then the test list.

**Say:** "It found this by reading the code and following the calls backwards. No AI chose these tests."

## 3. The explanation (30 seconds)
**Click:** "Explain". Then choose "日本語" and click "Explain" again.

**Say:** "Gemini only describes the result. Without a key, or if the free limit runs out, a basic summary appears instead."

## 4. A gap in the tests (30 seconds)
**Paste** this and click "Analyse":

```
--- a/demo-app/src/main/java/shop/Product.java
+++ b/demo-app/src/main/java/shop/Product.java
@@ -13 +13 @@
-        return name;
+        return name.trim();
```

**Say:** "No test reaches this method, so it tells me to add one."

## 5. Honest results (30 seconds)
**Say:** "I inserted 21 bugs. CodeRipple picked all 72 failing tests. Gemini picked 65, but skipped many more tests. CodeRipple is the cautious choice. The app is small, so I would not claim this for large systems."

## If something goes wrong
- **No internet or Gemini fails:** the basic summary appears. Carry on.
- **The page does not load:** show the command line instead.

```bash
.venv/bin/python -m engine.cli demo-app engine/samples/tax.diff
```
