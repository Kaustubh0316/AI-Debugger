# DebugLab — Live Demonstration Guide

## Before Starting
1. Ensure Docker Desktop is open and running.
2. Start Backend (Terminal 1):
   ```bash
   cd ~/Desktop/AI-Debugging-Learning-System
   .venv/bin/python backend/main.py
   ```
3. Start Frontend (Terminal 2):
   ```bash
   cd ~/Desktop/AI-Debugging-Learning-System
   npm --prefix frontend run dev
   ```
4. Open `http://localhost:5173` and verify **Backend connected** at the bottom.

## Step-by-Step Presentation Script
1. **Introduction & Architecture:** Explain DebugLab (Case Study No. 36) — built with React + CodeMirror, Flask (`:5001`), Google Gemini (`google-genai`), SQLite, and Docker (`python:3.12-slim`).
2. **UI Tour:** Point out the three-panel monochrome design: Left (Navigation & Session History), Center (CodeMirror Editor, Problem Description, `Test code` & `Analyze code` buttons), Right (AI Control Centre with 4 skills and 3 learning levels).
3. **Syntax Error Demo:** Paste `examples/syntax_error_sample.py`. Click **Test code** to show `SyntaxError` in Docker. Click **Analyze code** to show Gemini's 8-part beginner explanation. Point out the `"Suggestion only — not executed or verified"` badge.
4. **Runtime Error Demo:** Paste `examples/runtime_error_sample.py`. Run **Test code** (`ZeroDivisionError`) and **Analyze code**.
5. **Logical Error Demo:** Paste `examples/logical_error_sample.py`. Run **Test code** — it exits `0` and prints `20.0` (no exception!). Then run **Analyze code** with description `"Expected average of 10 and 20 to be 15.0"` to show how AI catches operator precedence. Manually fix `(a + b) / 2` and click **Test code** to verify `15.0`.
6. **Automated Report:** Click **Export report** on an analyzed session to download the 14-section Markdown debugging report.
7. **Session History & Controls:** Click a previous session in the left sidebar to restore it, delete a test session, and collapse/expand the right AI Control Centre.
8. **Wrap-Up:** Summarize security (`.env` key redaction, parameterized SQLite, non-root network-disabled Docker containers) and future scope (multi-language support, auth).
