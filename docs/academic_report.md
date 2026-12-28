# DebugLab — AI-Based Debugging & Error Explanation Learning System
## Academic Case Study Report (Case Study No. 36)

---

## 1. Title Page

- **Project Title:** DebugLab — AI-Based Debugging & Error Explanation Learning System
- **Case Study Number:** 36
- **Student Name:** [Insert Student Name]
- **Roll Number / PRN:** [Insert Roll Number]
- **Program / Year:** First-Year B.Tech Computer Science
- **Institution:** [Insert Institution Name]
- **Academic Year:** [Insert Academic Year]
- **Guide / Supervisor:** [Insert Supervisor Name]

---

## 2. Abstract

Beginner programmers frequently encounter syntax errors, runtime exceptions, and logical bugs that are difficult to diagnose from raw compiler or interpreter messages alone. DebugLab is a full-stack web application that pairs structured AI tutoring (powered by Google Gemini) with safe, isolated Python code execution (powered by Docker) and persistent session history (powered by SQLite). Rather than simply handing over corrected code, DebugLab guides students through an eight-part pedagogical explanation covering error type, cause, location, evidence, suggested correction, reasoning, and prevention tips, while keeping code execution strictly manual and isolated.

---

## 3. Introduction

Learning to debug is one of the most critical skills in introductory computer science. When students paste errors into general-purpose chatbots, they often receive rewritten code without understanding why the original program failed. DebugLab addresses this educational challenge by enforcing a structured tutoring workflow in a distraction-free monochrome dark workspace.

---

## 4. Problem Statement

1. **Cryptic Error Messages:** Beginners struggle to connect Python tracebacks and `SyntaxError` pointers to underlying programming concepts.
2. **Over-Reliance on Auto-Fixes:** Generic AI tools often replace student code without teaching debugging reasoning.
3. **Unsafe Code Execution:** Running student-submitted code directly on a web server risks host filesystem damage, infinite loops, or network abuse.
4. **Lack of Continuity:** Students lose track of previous debugging attempts without saved session history.

---

## 5. Objectives

- Provide structured, beginner-friendly explanations for syntax, runtime, and logical Python errors.
- Allow students to toggle debugging skills (`syntax`, `runtime`, `logical`, `explanation`) and explanation depth (`beginner`, `intermediate`, `advanced`).
- Ensure AI-generated corrections remain suggestions and are never executed automatically.
- Execute student Python code only on explicit user action inside isolated, resource-limited Docker containers.
- Persist debugging sessions in SQLite for review, restoration, and deletion.

---

## 6. Existing System

- **Standard IDEs / Python CLI:** Display raw tracebacks without conceptual explanations.
- **General AI Chatbots:** Lack structured pedagogical formatting, do not separate suggestions from verified execution, and do not offer integrated sandboxed testing with session history.

---

## 7. Proposed System

DebugLab integrates:
1. A **React + CodeMirror** three-panel monochrome workspace.
2. A **Flask REST API** separating AI analysis (`/api/analyze`) from isolated execution (`/api/execute`) and session management (`/api/sessions`).
3. A **Google Gemini AI layer** (`ai/prompts.py`, `ai/skills.py`, `ai/ai_service.py`) enforcing an 8-section educational response format.
4. A **Docker container runner** (`backend/code_executor.py`) enforcing non-root, network-disabled, read-only, resource-capped execution.
5. A **SQLite persistence layer** (`backend/database.py`) storing debugging sessions locally.

---

## 8. Functional Requirements

- Edit Python code in a syntax-highlighted CodeMirror editor.
- Enter an optional problem description.
- Select enabled AI skills and learning level in a collapsible AI Control Centre.
- Submit code for AI analysis (`Analyze code`) and view Markdown-formatted explanations.
- Manually run Python code (`Test code`) in Docker and view `stdout`, `stderr`, exit code, and timeout status.
- View, restore, and delete saved debugging sessions from the navigation sidebar.

---

## 9. Non-Functional Requirements

- **Security:** API key stored exclusively in backend `.env`; parameterized SQLite queries; non-root, network-disabled Docker containers with CPU, memory, PID, and timeout limits.
- **Reliability:** Duplicate submission prevention, structured JSON error responses, and container cleanup on timeouts.
- **Usability:** Monochrome dark theme, keyboard-accessible controls, ARIA labels, and `status`/`alert` live regions.

---

## 10. Technology Stack

- **Frontend:** React 19, Vite 8, JavaScript, CSS, `@uiw/react-codemirror`, `react-markdown`, `lucide-react`
- **Backend:** Python 3.14, Flask 3.1
- **AI:** Google Gemini API (`google-genai` 3.9.0)
- **Database:** SQLite (`sqlite3`)
- **Containerization:** Docker Desktop 29.10.1 (`python:3.12-slim`)
- **Testing:** Python `unittest`, Vitest 5.1, React Testing Library, jsdom, ESLint 10

---

## 11. System Architecture

```text
React Frontend (:5173) --(/api proxy)--> Flask Backend (:5001)
                                            |-- POST /api/analyze  --> ai_service.py --> Gemini API
                                            |-- POST /api/execute  --> code_executor.py --> Docker (python:3.12-slim)
                                            |-- GET/DELETE /api/sessions --> database.py --> SQLite (data/debuglab.db)
```

*[Architecture Diagram Placeholder: Insert exported PNG/SVG diagram if required by university template.]*

---

## 12. Module Description

- **`ai/prompts.py`:** Builds the 8-part tutoring prompt (`build_analysis_prompt`).
- **`ai/skills.py`:** Centralizes the 4 skill definitions (`syntax`, `runtime`, `logical`, `explanation`) and validates selections (`validate_skills`, `format_skills_for_prompt`).
- **`ai/ai_service.py`:** Loads `.env` credentials, validates input sizes, calls `genai.Client().models.generate_content()`, and redacts API keys from error messages.
- **`backend/database.py`:** Manages `debugging_sessions` in `data/debuglab.db` using parameterized SQLite queries.
- **`backend/code_executor.py`:** Runs submitted Python code via `docker run` with `stdin` input, strict security flags, 5s timeout, and `docker rm -f` cleanup.
- **`backend/main.py`:** Exposes `/api/health`, `/api/analyze`, `/api/execute`, and `/api/sessions` routes on port `5001`.
- **`frontend/src/components/`:** `AppLayout.jsx`, `NavigationPanel.jsx`, `MainWorkspace.jsx`, `CodeEditor.jsx`, and `AIControlPanel.jsx`.

---

## 13. Database Design

Table: `debugging_sessions` (stored in `data/debuglab.db`)

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Unique session identifier |
| `title` | `TEXT` | `NOT NULL` | Short title derived from description/code |
| `code` | `TEXT` | `NOT NULL` | Submitted Python source code |
| `problem_description` | `TEXT` | `NOT NULL` | Student's description of the issue |
| `enabled_skills` | `TEXT` | `NOT NULL` | JSON array of enabled skill IDs |
| `learning_level` | `TEXT` | `NOT NULL` | `beginner`, `intermediate`, or `advanced` |
| `analysis` | `TEXT` | `NOT NULL` | AI-generated Markdown explanation |
| `created_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 timestamp |

---

## 14. API Design

- `GET /api/health` → `200 { "status": "ok", "message": "Backend is running" }`
- `POST /api/analyze` → `200 { "success": true, "analysis": "...", "session_id": 1, "session": {...} }`
- `POST /api/execute` → `200 { "success": true, "execution": { "status": "completed"|"error"|"timeout", "stdout": "...", "stderr": "...", "exit_code": 0|1|null } }`
- `GET /api/sessions` → `200 { "success": true, "sessions": [...] }`
- `GET /api/sessions/<id>` → `200 { "success": true, "session": {...} }` or `404`
- `DELETE /api/sessions/<id>` → `200 { "success": true, "deleted_id": <id> }` or `404`

---

## 15. AI Integration

`ai_service.py` uses the official `google-genai` SDK. Prompts enforce beginner-friendly explanations, ask clarifying questions when logical intent is unclear, and explicitly forbid claiming that suggested corrections have been tested.

---

## 16. Docker-Based Code Execution

Each `Test code` click launches a fresh `python:3.12-slim` container with `--rm`, `--network none`, `--user 65534:65534`, `--cap-drop ALL`, `--security-opt no-new-privileges`, `--read-only`, `--tmpfs /tmp:rw,noexec,nosuid,size=16m`, `--cpus 0.5`, `--memory 128m`, `--memory-swap 128m`, `--pids-limit 64`, `shell=False`, and a 5-second timeout.

---

## 17. User Interface Description

The monochrome dark interface (`#080808` / `#111111` / `#181818` backgrounds, `#FFFFFF` primary text) uses a three-panel layout:
1. **Left (`NavigationPanel`):** New session button and saved session history with restore/delete controls.
2. **Center (`MainWorkspace`):** CodeMirror Python editor, problem description input, `Test code` and `Analyze code` buttons, separate Execution Output card, and AI Debugging Explanation card.
3. **Right (`AIControlPanel`):** Collapsible AI Control Centre for skill checkboxes and learning-level selection.

*[Screenshot Placeholder 1: Main DebugLab three-panel workspace]*  
*[Screenshot Placeholder 2: AI Debugging Explanation and Execution Output panels]*  
*[Screenshot Placeholder 3: Collapsed AI Control Centre and restored session history]*

---

## 18. Testing Methodology

- **Automated Backend Tests (`unittest`):** Mocked Gemini and mocked `subprocess.run` for fast, quota-free regression testing, plus temporary SQLite databases via `tempfile.TemporaryDirectory()`.
- **Automated Frontend Tests (Vitest + React Testing Library):** Mocked `fetch` and `@uiw/react-codemirror` in `jsdom`.
- **Live Verification:** Executed real Gemini text generation (Stage A) and real Flask-to-Docker container runs across sample Python programs (Stages F and H).

---

## 19. Test Cases and Results

- **Backend `unittest` suite:** `37` tests passed (`test_skills.py`, `test_database.py`, `test_code_executor.py`, `test_api.py`, `test_integration.py`).
- **Frontend Vitest suite:** `8` tests passed (`App.test.jsx`).
- **ESLint:** `0` errors, `0` warnings.
- **Vite production build:** Succeeded (`dist/` bundle generated).
- **Dependency audit (`npm audit --omit=dev`):** `0` vulnerabilities found.
- **Live Docker execution:** Verified basic output, arithmetic, `SyntaxError`, `ZeroDivisionError`, and timeout handling with `0` leftover containers.

---

## 20. Security Considerations

- Backend-only `.env` secret management with `.gitignore` exclusion and error redaction.
- Parameterized SQLite queries preventing SQL injection.
- Isolated Docker execution preventing host filesystem, network, and privilege access.

---

## 21. Limitations

- Single-user local design without authentication or rate limiting.
- Automated test suites mock external Gemini/Docker calls; live verification was run separately.
- Responsive mobile layout verified via CSS rules rather than automated browser screenshots.

---

## 22. Future Scope

- Multi-language Docker runners (C, C++, Java).
- User authentication and per-user rate limiting.
- Interactive execution trace visualization.

---

## 23. Conclusion

DebugLab demonstrates how structured AI tutoring, isolated container execution, and persistent session history can be combined into a safe, beginner-friendly debugging learning environment.

---

## 24. References

1. Google AI for Developers — Gemini API & `google-genai` Python SDK Documentation (https://ai.google.dev/gemini-api/docs)
2. Pallets Projects — Flask 3.1 Web Framework Documentation (https://flask.palletsprojects.com/)
3. Meta Open Source — React 19 Documentation (https://react.dev/)
4. Vite — Next Generation Frontend Tooling Documentation (https://vite.dev/)
5. CodeMirror 6 — Extensible Code Editor Documentation (https://codemirror.net/)
6. SQLite Consortium — SQLite & Python `sqlite3` Standard Library Documentation (https://docs.python.org/3/library/sqlite3.html)
7. Docker Inc. — Docker Engine & Container Security Reference (https://docs.docker.com/engine/security/)
