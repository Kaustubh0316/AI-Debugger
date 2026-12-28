# Test Execution Results & Evidence

**Date of Execution:** 2026-12-12  
**Environment:** macOS Apple Silicon (ARM64), Python 3.14.11 (`.venv`), Docker Desktop 29.10.1 (`python:3.12-slim`), Node/Vite 8.4.2

---

## 1. Five Formal Test Cases (Live Docker + Live Gemini)

| Test ID | Execution Type | Actual Result | Status |
| :--- | :--- | :--- | :--- |
| **TC-01** (Syntax Error) | Live Docker + Live Gemini | Original: `status=error`, `exit_code=1`, `SyntaxError: '(' was never closed`. Gemini explained missing `)`. Corrected: `status=completed`, `exit_code=0`, `Hello, DebugLab`. | **PASS** |
| **TC-02** (Runtime Error) | Live Docker + Live Gemini | Original: `status=error`, `exit_code=1`, `ZeroDivisionError: division by zero`. Gemini explained empty list division. Corrected: `status=completed`, `exit_code=0`, `Average: 0`. | **PASS** |
| **TC-03** (Logical Error) | Live Docker + Live Gemini | Original: `status=completed`, `exit_code=0`, `Average of 10 and 20: 20.0`. Gemini diagnosed `a + b / 2` precedence. Corrected: `status=completed`, `exit_code=0`, `Average of 10 and 20: 15.0`. | **PASS** |
| **TC-04** (Correct Program) | Live Docker | `status=completed`, `exit_code=0`, `stdout='5! = 120\n'`, `stderr=''`. | **PASS** |
| **TC-05** (Execution Timeout) | Live Docker | `status=timeout`, `exit_code=None`. `docker ps -a --filter "name=debuglab-exec-"` returned 0 containers. | **PASS** |

## 2. Automated Test Suites (Mocked External APIs / Temp SQLite)

- **Backend `unittest` (`.venv/bin/python -m unittest discover -s tests/backend -v`):** `40` tests passed (`test_skills.py`: 6, `test_database.py`: 5, `test_code_executor.py`: 8, `test_api.py`: 13, `test_integration.py`: 5, `test_report.py`: 3).
- **Frontend Vitest (`npm --prefix frontend run test:run`):** `9` tests passed in `App.test.jsx` (mocked `fetch` and CodeMirror).
- **ESLint (`npm --prefix frontend run lint`):** `0` errors, `0` warnings.
- **Vite Build (`npm --prefix frontend run build`):** Succeeded.
- **Dependency Audit (`npm --prefix frontend audit --omit=dev`):** `0` vulnerabilities found.

## 3. Manual Browser Screenshot Checklist (`evidence/`)
Save screenshots in `docs/SUBMISSION/TESTING/evidence/` during your live demonstration:
1. `01_main_interface.png` — Three-panel monochrome workspace with `Backend connected`.
2. `02_syntax_error_demo.png` — Syntax error `Execution Output` + Gemini `AI Debugging Explanation`.
3. `03_runtime_error_demo.png` — Runtime error `ZeroDivisionError` + Gemini explanation.
4. `04_logical_error_demo.png` — Logical error (`20.0`) + Gemini diagnosis.
5. `05_corrected_execution.png` — Manually edited corrected code (`15.0`) succeeding in Docker.
6. `06_session_history_and_collapse.png` — Restored session in left sidebar + collapsed AI Control Centre.
7. `07_exported_report.png` — Downloaded `.md` report opened in editor/preview.
