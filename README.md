# DebugLab — AI-Based Debugging & Error Explanation Learning System

**Case Study No. 36**

---

## Project Overview

DebugLab is an educational debugging and error-explanation web application designed for beginner Python programmers. Instead of silently rewriting broken code, DebugLab teaches students *what* went wrong, *why* it happened, *where* the issue is located, and *how* to prevent similar bugs—while keeping AI suggestions separate from explicit, Docker-isolated code execution.

## Abstract

Beginner programmers frequently struggle to interpret raw Python tracebacks, syntax errors, and subtle logical bugs. Standard AI code assistants often return corrected code without explaining the underlying programming concept, while executing untrusted code directly on a host server introduces security risks. DebugLab combines Google Gemini-powered structured tutoring (`ai/`), isolated Docker container execution (`backend/code_executor.py`), and persistent SQLite session history (`backend/database.py`) behind a monochrome dark React + CodeMirror workspace.

## Problem Statement

1. **Cryptic Error Messages:** Beginners struggle to connect Python tracebacks and `SyntaxError` pointers to underlying concepts.
2. **Over-Reliance on Auto-Fixes:** Generic AI tools often replace student code without teaching debugging reasoning.
3. **Unsafe Code Execution:** Running submitted code directly on the web server host risks filesystem damage, infinite loops, or network abuse.
4. **Lack of Continuity:** Students lose track of previous debugging attempts without saved session history.

## Objectives

- Explain **syntax**, **runtime**, and **logical** Python errors in beginner-friendly language.
- Ask clarifying questions when a student's intended behavior is unclear rather than guessing.
- Keep AI-generated corrections clearly labeled as **suggestions** (never executed automatically).
- Allow students to explicitly test Python code in an isolated, resource-limited Docker container.
- Persist debugging sessions in SQLite so students can revisit, restore, and delete past sessions.

## Key Features

- **Structured 8-Part AI Tutoring:** Error Type, What Happened, Why It Happened, Where Is the Issue, Evidence, Suggested Correction, Explanation of the Correction, and Prevention Tips.
- **Configurable AI Skills:** Toggle `syntax`, `runtime`, `logical`, and `explanation` skills plus learning depth (`beginner`, `intermediate`, `advanced`) in the collapsible AI Control Centre.
- **Isolated Code Execution (`Test code`):** Explicit-click execution inside non-root, network-disabled, read-only Docker containers (`python:3.12-slim`) with CPU, memory, PID, and 5-second timeout limits.
- **Persistent Session History:** Save, browse, restore, and delete debugging sessions via SQLite (`data/debuglab.db`).
- **Monochrome Dark UI:** Three-panel layout with CodeMirror 6 Python editor and XSS-safe Markdown analysis rendering.

## Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend** | React 19, Vite 8, JavaScript, Standard CSS, CodeMirror (`@uiw/react-codemirror`), `react-markdown`, `lucide-react` |
| **Backend** | Python 3.14, Flask 3.1 (port `5001`) |
| **AI** | Google Gemini API via official `google-genai` Python SDK (`3.9.0`) |
| **Database** | SQLite (`sqlite3`) |
| **Execution** | Docker Desktop (ARM64 / `python:3.12-slim`) |
| **Testing** | Python `unittest`, Vitest, React Testing Library, jsdom, ESLint |

## System Architecture

See [docs/architecture_diagram.svg](docs/architecture_diagram.svg) for the vector diagram.

```text
+-------------------------------------------------------------------+
|                     React + Vite Frontend (:5173)                 |
|  [NavigationPanel]   [MainWorkspace + CodeMirror]  [AIControlPanel]|
+---------------------------+-----------------------+---------------+
                            | /api/* (Vite Proxy)   |
                            v                       v
+-------------------------------------------------------------------+
|                      Flask Backend API (:5001)                    |
|  GET  /api/health          POST /api/analyze     POST /api/execute|
|  GET  /api/sessions        GET/DELETE /api/sessions/<id>          |
+-------------+------------------------+--------------------+-------+
              |                        |                    |
              v                        v                    v
+-------------------+    +-----------------------+   +--------------+
|  AI Layer (ai/)   |    |  SQLite (data/)       |   | Docker CLI   |
|  - prompts.py     |    |  - debuglab.db        |   | python:3.12  |
|  - skills.py      |    |  - debugging_sessions |   | -slim        |
|  - ai_service.py  |    +-----------------------+   | --network    |
|  -> Gemini API    |                                |   none       |
+-------------------+                                +--------------+
```

## Folder Structure

```text
AI-Debugging-Learning-System/
├── README.md
├── .gitignore
├── .env.example
├── requirements.txt
├── ai/
│   ├── ai_service.py         # Gemini SDK client, input caps, error redaction
│   ├── prompts.py            # 8-section beginner tutoring prompt builder
│   └── skills.py             # Centralized skill definitions & validation
├── backend/
│   ├── main.py               # Flask routes & 64 KB payload limit on port 5001
│   ├── database.py           # Parameterized SQLite CRUD for debugging_sessions
│   └── code_executor.py      # Isolated Docker Python runner
├── docs/
│   ├── architecture_diagram.svg
│   ├── academic_report.md
│   ├── DebugLab_Academic_Report.docx
│   ├── STAGE_H_REPORT.md
│   ├── STAGE_I_REPORT.md
│   ├── STAGE_J_REPORT.md
│   └── STAGE_K_REPORT.md
├── examples/                 # Sample Python programs (syntax, runtime, logical, working)
├── frontend/
│   ├── package.json
│   ├── vite.config.js        # Proxies /api to http://127.0.0.1:5001
│   └── src/
│       ├── App.jsx
│       ├── App.css
│       ├── components/
│       │   ├── layout/AppLayout.jsx
│       │   ├── navigation/NavigationPanel.jsx
│       │   ├── workspace/MainWorkspace.jsx
│       │   ├── workspace/CodeEditor.jsx
│       │   └── controls/AIControlPanel.jsx
│       └── __tests__/App.test.jsx
└── tests/
    └── backend/
        ├── test_api.py
        ├── test_code_executor.py
        ├── test_database.py
        ├── test_integration.py
        └── test_skills.py
```

## Prerequisites (macOS Apple Silicon)

- Python 3.14+
- Node.js & npm
- Docker Desktop for Mac (for isolated `Test code` execution)
- A Google Gemini API key

## Installation & Environment Configuration

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Set your values in `.env` (never commit `.env` to Git):
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   GEMINI_MODEL=your_selected_gemini_model
   FLASK_DEBUG=true
   ```

## Backend Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Frontend Setup

```bash
npm --prefix frontend install
```

## Docker Setup

1. Open **Docker Desktop** and wait until the Docker Engine is running.
2. Pull the Python image used by `backend/code_executor.py`:
   ```bash
   docker pull python:3.12-slim
   ```

## Application Launch Instructions

Start the Flask backend on port `5001` in Terminal 1:

```bash
.venv/bin/python backend/main.py
```

Start the Vite frontend on port `5173` in Terminal 2:

```bash
npm --prefix frontend run dev
```

Open `http://localhost:5173` in your browser.

## API Documentation

- `GET /api/health` — Returns backend status (`200 OK`).
- `POST /api/analyze` — Validates `{ code, problem_description, enabled_skills, learning_level }`, calls Gemini, saves the session on success, and returns `{ success, analysis, session_id, session }`.
- `POST /api/execute` — Validates `{ code }`, runs it inside an isolated Docker container, and returns `{ success, execution: { status, stdout, stderr, exit_code } }`.
- `GET /api/sessions` — Lists saved debugging sessions (newest first).
- `GET /api/sessions/<id>` — Retrieves a single saved session (`404` if missing).
- `DELETE /api/sessions/<id>` — Deletes a saved session (`404` if missing).

## Database Information

SQLite stores saved sessions in `data/debuglab.db` (table `debugging_sessions`). Both `data/` and `*.db` are excluded in `.gitignore`.

## AI Integration

`ai/ai_service.py` uses the official `google-genai` SDK (`genai.Client(api_key=...)`) with prompts from `ai/prompts.py` and skill validation from `ai/skills.py`. Input sizes are capped (`10,000` chars for code, `2,000` chars for description), and API keys are redacted (`[REDACTED]`) from any error message.

## Code Execution Workflow

1. Student clicks **Test code** explicitly.
2. Frontend sends `POST /api/execute` with `{ code }`.
3. `backend/code_executor.py` passes code via `stdin` (`python -`) into a fresh `python:3.12-slim` container (`--network none`, `--user 65534:65534`, `--cap-drop ALL`, `--security-opt no-new-privileges`, `--read-only`, `--tmpfs /tmp:rw,noexec,nosuid,size=16m`, `--cpus 0.5`, `--memory 128m`, `--memory-swap 128m`, `--pids-limit 64`, `--rm`, 5s timeout).
4. `stdout`, `stderr`, and `exit_code` (or `timeout`) are returned separately from AI analysis.

## Testing Instructions

**Backend (37 unit + scenario tests with mocked AI/Docker and temp SQLite DBs):**
```bash
.venv/bin/python -m unittest discover -s tests/backend -v
```

**Frontend (8 Vitest + React Testing Library tests):**
```bash
npm --prefix frontend run test:run
```

**Lint, Security Audit & Production Build:**
```bash
npm --prefix frontend run lint
npm --prefix frontend audit --omit=dev
npm --prefix frontend run build
```

## Security Considerations

- `GEMINI_API_KEY` is read only on the backend from `.env` and redacted from error messages.
- Flask enforces `MAX_CONTENT_LENGTH = 64 * 1024` (64 KB).
- All SQLite queries use parameterized `?` placeholders.
- Student code is never executed on the Flask host; Docker containers run non-root with no network, no host mounts, and strict resource/timeout limits.

## Known Limitations

- Single-user local design without authentication or per-IP rate limiting.
- `subprocess.run(..., capture_output=True, timeout=5)` buffers stdout/stderr for up to 5 seconds before `_truncate_output()` caps it at 10,000 characters.
- Automated `unittest` and `Vitest` suites mock Gemini/Docker calls; live verification was run separately.

## Future Scope

- Multi-language execution containers (C, C++, Java).
- Per-user authentication, rate limiting, and streaming byte-capped container output.
- Interactive step-by-step variable trace visualization.

## Conclusion

DebugLab demonstrates how structured Gemini AI tutoring, isolated Docker code execution, and persistent SQLite session history can work together safely to help beginner programmers learn debugging rather than merely copying fixes.
