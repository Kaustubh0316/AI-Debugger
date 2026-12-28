# Supporting Technical Reference & Test Evidence

## 1. Backend Test Suite (`tests/backend/`)
- Command: `.venv/bin/python -m unittest discover -s tests/backend -v`
- Observed Result: **40 tests passed in 0.070s (`OK`)**
  - `test_skills.py`: 6 tests
  - `test_database.py`: 5 tests
  - `test_code_executor.py`: 8 tests
  - `test_api.py`: 13 tests
  - `test_integration.py`: 5 tests
  - `test_report.py`: 3 tests

## 2. Frontend Test Suite (`frontend/src/__tests__/App.test.jsx`)
- Command: `npm --prefix frontend run test:run`
- Observed Result: **1 test file, 9 tests passed in 1.30s**
- ESLint (`npm --prefix frontend run lint`): `0` errors, `0` warnings
- Production Build (`npm --prefix frontend run build`): succeeded in `302ms`
- Production Dependency Audit (`npm --prefix frontend audit --omit=dev`): `found 0 vulnerabilities`

## 3. Live External Verification
- **Live Docker (`python:3.12-slim`):** `TC-01` (syntax error), `TC-02` (runtime error), `TC-03` (logical error), `TC-04` (working program), `TC-05` (2s timeout), and bounded-output test (`print("A" * 50000)` → `len=10023`, `truncated=True`) all passed with `0` leftover containers.
- **Live Gemini (`gemini-4-hydrogen`):** Verified live explanations for `syntax_error_sample.py`, `runtime_error_sample.py`, `logical_error_sample.py`, and all 9 prompt-comparison runs (`docs/SUBMISSION/PROMPT_VERSIONS/`).
- **Live Flask + Vite Startup:** Flask (`127.0.0.1:5001/api/health`) and Vite proxy (`localhost:5173/api/health`) returned `{"message":"Backend is running","status":"ok"}`; `localhost:5173/` returned HTTP `200`.
