# DebugLab — AI-Based Debugging and Error Explanation Learning System
## Complete Software Project Documentation (Case Study No. 36)

**Document Version:** 1.0  
**Project Category:** Artificial Intelligence / Software Development / Educational Technology  
**Primary Programming Language:** Python  

---

## FRONT MATTER

### A. Cover Page

- **Project Title:** DebugLab — AI-Based Debugging and Error Explanation Learning System
- **Case Study Number:** 36
- **Institution:** [University Name]
- **Degree / Programme:** B.Tech Computer Science and Engineering
- **Prepared By:** [Student Name]
- **Roll Number / PRN:** [Roll Number / PRN]
- **Supervisor:** [Supervisor Name]
- **Academic Year:** [Academic Year]
- **Submission Date:** [Submission Date]

---

### B. Certificate

This is to certify that the project report entitled **"DebugLab — AI-Based Debugging and Error Explanation Learning System (Case Study No. 36)"** is a bonafide record of project work carried out by **[Student Name]** (Roll No. / PRN: **[Roll Number / PRN]**) in partial fulfillment of the requirements for the award of the degree of **B.Tech in Computer Science and Engineering** at **[University Name]** during the academic year **[Academic Year]**.

- **Supervisor:** [Supervisor Name] — Signature: `__________________` — Date: `__________`
- **Head of Department:** [HOD Name] — Signature: `__________________` — Date: `__________`
- **External Examiner:** [Examiner Name] — Signature: `__________________` — Date: `__________`

---

### C. Declaration

I, **[Student Name]**, hereby declare that the project work presented in this report entitled **"DebugLab — AI-Based Debugging and Error Explanation Learning System"** has been carried out by me under the guidance of **[Supervisor Name]**. The software implementation, documentation, and test records reported herein are authentic to the best of my knowledge and have not been submitted elsewhere for the award of any other degree.

- **Student Name:** [Student Name]
- **Signature:** `__________________` *(Unsigned template)*
- **Date:** [Submission Date]

---

### D. Acknowledgement

I express my sincere gratitude to **[Supervisor Name]**, Department of Computer Science and Engineering, **[University Name]**, for their guidance and encouragement throughout the development of DebugLab. I also thank the faculty members, laboratory staff, and peers who provided constructive feedback during testing and documentation.

---

### E. Abstract

Beginner programmers frequently struggle to diagnose Python syntax errors, runtime exceptions, and subtle logical mistakes using raw interpreter tracebacks alone. General-purpose AI assistants often return corrected code without explaining the underlying programming concepts, whereas executing untrusted student code directly on a web server introduces security risks. **DebugLab (Case Study No. 36)** addresses these challenges by combining structured Google Gemini tutoring (`ai/`), isolated Docker container execution (`backend/code_executor.py`), automated Markdown debugging report generation (`backend/report_generator.py`), and persistent SQLite session history (`backend/database.py`) behind a monochrome dark React 19 and CodeMirror 6 workspace (`frontend/`).

Rather than automatically rewriting or running code, DebugLab enforces a strict separation between **AI analysis** (`POST /api/analyze`) and **manual isolated execution** (`POST /api/execute`), labeling all AI corrections as unverified suggestions. Verification across the completed system includes `40` passing Python `unittest` cases, `9` passing Vitest/React Testing Library cases, `0` ESLint errors, a clean Vite production build, `0` production `npm audit` vulnerabilities, live Docker execution across five formal test cases (`TC-01`–`TC-05`) with zero leftover containers, and live Gemini evaluations across three error types and three prompt designs. Remaining limitations include single-user local architecture without authentication or rate limiting, a mutable Docker image tag (`python:3.12-slim`), and manual browser screenshot capture reserved for the final demonstration.

---

### F. Table of Contents

- **Front Matter:** Cover Page, Certificate, Declaration, Acknowledgement, Abstract, Table of Contents, List of Figures, List of Tables, List of Abbreviations
- **Chapter 1:** Introduction
- **Chapter 2:** Existing System and Proposed System
- **Chapter 3:** Requirements Analysis
- **Chapter 4:** System Architecture and Design
- **Chapter 5:** Technology Stack and Tools
- **Chapter 6:** Detailed Module Implementation
- **Chapter 7:** Artificial Intelligence and Prompt Engineering
- **Chapter 8:** Docker-Based Code Execution
- **Chapter 9:** Database and Session Management
- **Chapter 10:** API Documentation
- **Chapter 11:** User Interface and User Workflows
- **Chapter 12:** Testing and Quality Assurance
- **Chapter 13:** Security and Reliability
- **Chapter 14:** Development Methodology and Implementation History
- **Chapter 15:** Deployment and Execution Guide
- **Chapter 16:** College Submission Requirements
- **Chapter 17:** Project Results and Discussion
- **Chapter 18:** Limitations and Future Scope
- **Chapter 19:** Conclusion
- **Chapter 20:** References and Appendices (A–K)

---

### G. List of Figures

| Figure | Description | Source File |
| :--- | :--- | :--- |
| Figure 1 | Overall System Architecture | `diagrams/01_system_architecture.mmd` |
| Figure 2 | Level 0 Context Data Flow Diagram | `diagrams/02_dfd_level_0.mmd` |
| Figure 3 | Level 1 Data Flow Diagram | `diagrams/03_dfd_level_1.mmd` |
| Figure 4 | Use Case Diagram | `diagrams/04_use_case_diagram.mmd` |
| Figure 5 | AI Debugging Activity Diagram | `diagrams/05_activity_ai_debugging.mmd` |
| Figure 6 | Docker Execution Activity Diagram | `diagrams/06_activity_docker_execution.mmd` |
| Figure 7 | Session Management Activity Diagram | `diagrams/07_activity_session_management.mmd` |
| Figure 8 | AI Analysis Sequence Diagram | `diagrams/08_sequence_ai_analysis.mmd` |
| Figure 9 | Docker Execution Sequence Diagram | `diagrams/09_sequence_docker_execution.mmd` |
| Figure 10 | Component Diagram | `diagrams/10_component_diagram.mmd` |
| Figure 11 | Deployment Diagram | `diagrams/11_deployment_diagram.mmd` |
| Figure 12 | Database ER Diagram (`debugging_sessions`) | `diagrams/12_database_er_diagram.mmd` |
| Figures 13–25 | Application Screenshots (Placeholders) | `screenshots/SCREENSHOT_PLACEHOLDERS.md` |

---

### H. List of Tables

| Table | Description | Chapter |
| :--- | :--- | :--- |
| Table 2.1 | Conventional Debugging vs. DebugLab Comparison | Chapter 2 |
| Table 3.1 | Functional Requirements (`FR-01`–`FR-19`) | Chapter 3 |
| Table 3.2 | Verified Software & Runtime Versions | Chapter 3 |
| Table 5.1 | Approved Technology Stack Justification | Chapter 5 |
| Table 7.1 | Prompt Version Comparison Summary | Chapter 7 |
| Table 8.1 | Docker Security Flags & Resource Limits | Chapter 8 |
| Table 9.1 | `debugging_sessions` SQLite Schema | Chapter 9 |
| Table 10.1 | Flask REST API Endpoints | Chapter 10 |
| Table 12.1 | Automated & Live Test Summary | Chapter 12 |
| Table 12.2 | Five College Test Cases (`TC-01`–`TC-05`) | Chapter 12 |
| Table 13.1 | Security Audit Findings (`SEC-01`–`SEC-06`) | Chapter 13 |

---

### I. List of Abbreviations

| Abbreviation | Meaning |
| :--- | :--- |
| **AI** | Artificial Intelligence |
| **API** | Application Programming Interface |
| **ARM64** | 64-bit ARM Architecture (Apple Silicon) |
| **CLI** | Command-Line Interface |
| **CPU** | Central Processing Unit |
| **CRUD** | Create, Read, Update, Delete |
| **CSS** | Cascading Style Sheets |
| **DFD** | Data Flow Diagram |
| **DOCX** | Office Open XML Document |
| **ER** | Entity-Relationship |
| **FR / NFR** | Functional Requirement / Non-Functional Requirement |
| **HTTP / HTTPS** | Hypertext Transfer Protocol / Secure |
| **JSON** | JavaScript Object Notation |
| **PID** | Process Identifier |
| **REST** | Representational State Transfer |
| **SDK** | Software Development Kit |
| **SQL** | Structured Query Language |
| **UI** | User Interface |
| **UTC** | Coordinated Universal Time |
| **XSS** | Cross-Site Scripting |

---

## CHAPTER 1 — INTRODUCTION

### 1.1 Introduction to DebugLab
DebugLab is a full-stack educational debugging platform designed specifically for beginner Python programmers. It integrates an interactive CodeMirror 6 Python editor, configurable AI tutoring powered by Google Gemini, an isolated Docker container runner, SQLite session persistence, and automated Markdown report export into a monochrome dark web interface.

### 1.2 Background of the Project
First-year computer science students spend significant time diagnosing syntax errors, runtime exceptions, and logical mistakes. While modern AI assistants can generate working code, unguided code replacement deprives learners of the reasoning skills required to understand why a program failed.

### 1.3 Problem Identification
Beginners routinely face four obstacles: (1) cryptic interpreter tracebacks, (2) inability to distinguish syntax, runtime, and logical errors, (3) blind copy-pasting of AI fixes without comprehension, and (4) unsafe or inconsistent code-testing workflows.

### 1.4 Problem Statement
There is a need for an educational debugging system that explains *what* went wrong, *why* it occurred, *where* the fault lies, and *how* to prevent it—while keeping AI suggestions strictly separated from manual, sandboxed execution and preserving session history for review.

### 1.5 Motivation
By structuring AI output into pedagogical sections and requiring explicit student action to execute code inside an isolated container, DebugLab encourages active learning and safe experimentation.

### 1.6 Project Vision
To provide a distraction-free, beginner-friendly debugging companion that teaches computational thinking and debugging methodology rather than acting as an opaque code generator.

### 1.7 Project Objectives
1. Explain **syntax**, **runtime**, and **logical** errors clearly in beginner-friendly language.
2. Answer the seven core learning questions: what occurred, why it occurred, where it is located, supporting evidence, suggested correction, why the correction works, and prevention tips.
3. Ask clarifying questions when a student's logical intent is ambiguous instead of guessing.
4. Execute Python code only upon explicit user request inside an isolated Docker container.
5. Persist debugging sessions in SQLite and generate structured Markdown debugging reports.

### 1.8 Proposed Solution
DebugLab separates responsibilities across a React/Vite frontend (`:5173`), a Flask REST backend (`:5001`), a Google Gemini AI layer (`ai/`), a Docker-based Python runner (`backend/code_executor.py`), a SQLite persistence layer (`backend/database.py`), and a Markdown report generator (`backend/report_generator.py`).

### 1.9 Target Audience
First-year B.Tech Computer Science students, introductory programming learners, and instructors demonstrating debugging concepts.

### 1.10 Project Scope
Covers Python 3 debugging across four skills (`syntax`, `runtime`, `logical`, `explanation`) and three learning levels (`beginner`, `intermediate`, `advanced`), isolated container execution, session history, and Markdown report export.

### 1.11 Project Boundaries
DebugLab is scoped to single-user local execution on macOS (Apple Silicon ARM64) for Python programs up to 10,000 characters. Multi-user authentication, public internet hosting, and non-Python compilers are outside current scope.

### 1.12 Expected Outcomes
Students receive structured explanations, verify fixes manually in Docker, retain searchable session history, and export formal debugging reports for academic submission.

### 1.13 Organization of the Report
Chapters 2–3 cover existing approaches and requirements; Chapters 4–6 detail architecture, tech stack, and modules; Chapters 7–11 cover AI, Docker, SQLite, APIs, and UI; Chapters 12–16 cover testing, security, development history, deployment, and college deliverables; Chapters 17–20 present results, limitations, conclusion, references, and appendices.

---

## CHAPTER 2 — EXISTING SYSTEM AND PROPOSED SYSTEM

### 2.1 Existing Approach
Beginners conventionally debug Python using terminal tracebacks, manual `print()` inspection, official documentation, online Q&A forums, general-purpose AI chatbots, and trial-and-error edits.

### 2.2 Limitations of Conventional Approaches
- Raw tracebacks report *where* Python stopped but not *why* the underlying concept failed.
- General AI chatbots often rewrite entire programs without explaining the mistake or verifying intent.
- Executing untrusted or buggy code directly on a host machine risks infinite loops or accidental file modification.
- Terminal sessions provide no structured history linking code, problem descriptions, explanations, and test outputs.

### 2.3 Proposed System
DebugLab combines CodeMirror editing, skill-filtered Gemini explanations, explicit Docker-isolated execution (`Test code`), SQLite session persistence, and automated report generation inside a unified three-panel monochrome interface.

### 2.4 Comparative Analysis

| Feature / Criterion | Conventional Debugging | DebugLab (Proposed System) |
| :--- | :--- | :--- |
| **Error Explanation** | Raw interpreter traceback only | Structured 8-part beginner tutoring explanation |
| **Logical Bug Handling** | Manual tracing; chatbots often guess | Asks clarifying questions when intent is unclear |
| **Code Execution Safety** | Runs directly on host OS | Runs in non-root, network-disabled Docker container |
| **AI vs. Execution Separation** | Often conflated | Strictly separate (`Analyze code` vs. `Test code`) |
| **Session Continuity** | Lost when terminal closes | Persisted in SQLite (`data/debuglab.db`) |
| **Formal Reporting** | Manual copy-paste | Automated 14-section Markdown report export |

*Note: DebugLab is an educational assistant; it does not replace professional step-through IDE debuggers or guarantee error-free code.*

### 2.5 Advantages of the Proposed System
Teaches debugging reasoning, prevents accidental host damage, preserves learning history, and produces verifiable academic documentation.

---

## CHAPTER 3 — REQUIREMENTS ANALYSIS

### 3.1 Functional Requirements

| ID | Requirement | Implemented Component |
| :--- | :--- | :--- |
| **FR-01** | Python code editor with syntax highlighting & line numbers | `CodeEditor.jsx` (CodeMirror 6) |
| **FR-02** | Problem description text input | `MainWorkspace.jsx` |
| **FR-03** | AI debugging analysis via Gemini | `ai_service.py`, `POST /api/analyze` |
| **FR-04** | Syntax, Runtime, Logical, and Code Explanation skills | `ai/skills.py`, `AIControlPanel.jsx` |
| **FR-05** | Beginner, Intermediate, and Advanced learning levels | `backend/main.py`, `AIControlPanel.jsx` |
| **FR-06** | Manual Python execution via explicit `Test code` click | `MainWorkspace.jsx`, `POST /api/execute` |
| **FR-07** | Isolated Docker container execution | `backend/code_executor.py` |
| **FR-08** | Separate `stdout`, `stderr`, exit code, and timeout display | `MainWorkspace.jsx` |
| **FR-09** | Execution timeout enforcement (5s) and container cleanup | `backend/code_executor.py` |
| **FR-10** | Save debugging session on successful analysis | `backend/database.py`, `POST /api/analyze` |
| **FR-11** | List, restore, and delete saved sessions | `NavigationPanel.jsx`, `/api/sessions*` |
| **FR-12** | Collapsible AI Control Centre preserving settings | `AppLayout.jsx`, `AIControlPanel.jsx` |
| **FR-13** | Automated 14-section Markdown debugging report export | `backend/report_generator.py`, `/report` |
| **FR-14** | Accessible loading, empty, and error states | `MainWorkspace.jsx`, `NavigationPanel.jsx` |

### 3.2 Non-Functional Requirements
- **Security:** Backend-only `.env` API key, key redaction, 64 KB HTTP payload cap, parameterized SQLite, non-root/network-disabled Docker.
- **Reliability:** Duplicate submission prevention, graceful handling of unavailable Docker/Gemini, bounded stream readers.
- **Usability & Accessibility:** Monochrome dark theme, keyboard-focusable controls, `aria-label`, `aria-expanded`, `role="status"`, `role="alert"`.
- **Maintainability:** Modular separation of `ai/`, `backend/`, `frontend/`, and `tests/`.

### 3.3 Hardware Requirements
- **Verified Development Hardware:** Apple Silicon (ARM64) Mac with ~7.75 GiB Docker Engine memory allocation.
- **Suggested Minimum:** Dual-core CPU, 8 GB RAM (for Docker Desktop + browser + Node/Python), 2 GB free disk space.

### 3.4 Software Requirements (Verified Versions)

| Software / Package | Verified Version |
| :--- | :--- |
| Python | `3.14.11` |
| Node.js / npm | `v26.11.1` / `11.20.0` |
| Flask | `3.1.3` |
| `google-genai` | `3.9.0` |
| `python-dotenv` | `1.2.4` |
| React / React DOM | `^19.3.1` |
| Vite | `^8.4.0` (`8.4.2` built) |
| `@uiw/react-codemirror` / `@codemirror/lang-python` | `^4.25.14` / `^6.2.1` |
| `react-markdown` / `lucide-react` | `^10.1.0` / `^1.90.0` |
| Vitest / Testing Library React / ESLint | `^5.1.2` / `^16.3.3` / `^10.15.0` |
| Docker Desktop / Image | `29.10.1` / `python:3.12-slim` |

### 3.5 User Requirements
Basic familiarity with Python syntax, a web browser, and local backend/frontend startup commands.

### 3.6 Constraints and Assumptions
Requires active internet connectivity and valid Gemini API quota for AI analysis; requires Docker Desktop running for `Test code`; assumes single-user local usage.

---

## CHAPTER 4 — SYSTEM ARCHITECTURE AND DESIGN

### 4.1 Architecture Overview
DebugLab follows a decoupled client-server architecture with three distinct backend execution paths orchestrated by Flask on port `5001`: (1) **AI Analysis Path** to Google Gemini, (2) **Code Execution Path** to isolated Docker containers, and (3) **Persistence & Reporting Path** to SQLite.

### 4.2 Architecture Diagram
```text
USER (Browser at http://localhost:5173)
  │
  ▼
REACT FRONTEND (App.jsx -> AppLayout.jsx)
  ├── NavigationPanel.jsx  (Session History, New Session, Delete)
  ├── MainWorkspace.jsx    (CodeEditor.jsx, Problem Input, Analyze, Test, Export Report)
  └── AIControlPanel.jsx   (4 Skills, 3 Learning Levels, Collapsible Rail)
  │
  ▼  (/api/* Vite Proxy -> http://127.0.0.1:5001)
FLASK BACKEND (backend/main.py)
  ├── [AI Analysis Path]   -> ai/ai_service.py -> ai/prompts.py + ai/skills.py -> Google Gemini API
  ├── [Code Execution Path]-> backend/code_executor.py -> Docker Container (python:3.12-slim)
  └── [Persistence Path]   -> backend/database.py + backend/report_generator.py -> SQLite (data/debuglab.db)
```
*(Editable Mermaid source: `diagrams/01_system_architecture.mmd`)*

### 4.3–4.13 Detailed Architecture & UML Diagrams
- **Frontend Architecture:** `AppLayout.jsx` centralizes shared state (`code`, `problemDescription`, `analysis`, `enabledSkills`, `learningLevel`, `sessions`, `activeSessionId`, `workspaceKey`, `isControlsCollapsed`).
- **Backend Architecture:** `backend/main.py` enforces `MAX_CONTENT_LENGTH = 64 * 1024`, validates JSON inputs, and delegates cleanly to `ai/`, `database.py`, `code_executor.py`, and `report_generator.py`.
- **Editable Diagram Files (`docs/PROJECT_DOCUMENTATION/diagrams/`):**
  - `01_system_architecture.mmd` (System Architecture)
  - `02_dfd_level_0.mmd` & `03_dfd_level_1.mmd` (Level 0 & Level 1 DFDs)
  - `04_use_case_diagram.mmd` (Use Case Diagram)
  - `05_activity_ai_debugging.mmd`, `06_activity_docker_execution.mmd`, `07_activity_session_management.mmd` (Activity Diagrams)
  - `08_sequence_ai_analysis.mmd` & `09_sequence_docker_execution.mmd` (Sequence Diagrams)
  - `10_component_diagram.mmd`, `11_deployment_diagram.mmd`, `12_database_er_diagram.mmd` (Component, Deployment & ER Diagrams)

---

## CHAPTER 5 — TECHNOLOGY STACK AND TOOLS

| Category | Technology | Justification |
| :--- | :--- | :--- |
| **Frontend UI** | React 19, Vite 8, JavaScript, CSS | Fast HMR dev server, built-in `/api` proxy, zero heavy state libraries needed |
| **Editor & Output** | CodeMirror 6, `react-markdown`, `lucide-react` | Syntax-highlighted Python editing and XSS-safe Markdown rendering |
| **Backend API** | Python 3.14, Flask 3.1, `python-dotenv` | Lightweight REST routing and clean `.env` secret loading |
| **AI SDK** | `google-genai` (`3.9.0`) | Official Google Gemini SDK with typed `errors.APIError` handling |
| **Database** | SQLite (`sqlite3`) | Zero-configuration embedded relational storage in `data/debuglab.db` |
| **Sandboxing** | Docker (`python:3.12-slim`) | OS-level namespace, cgroup, capability, and network isolation |
| **Testing & Lint** | `unittest`, Vitest, Testing Library, jsdom, ESLint | Full unit, component, API, lint, and build verification |

---

## CHAPTER 6 — DETAILED MODULE IMPLEMENTATION

### 6.1 Frontend Modules (`frontend/src/`)
- **`App.jsx`:** Checks `GET /api/health` on mount and displays `Backend connected` / `Backend disconnected`.
- **`AppLayout.jsx`:** Holds session list, active session ID, `workspaceKey` (resets stale execution state on session switch), and collapsible panel state.
- **`NavigationPanel.jsx`:** Renders `New debugging session`, `Current session`, and scrollable `CHAT HISTORY` with select and delete buttons.
- **`MainWorkspace.jsx`:** Manages `isLoading` (AI), `isExecuting` (Docker), `executionResult`, and `Export report` download via Blob URL.
- **`CodeEditor.jsx`:** Configures `@uiw/react-codemirror` with `@codemirror/lang-python` and monochrome dark `EditorView.theme`.
- **`AIControlPanel.jsx`:** Renders 4 skill checkboxes (`syntax`, `logical`, `runtime`, `explanation`), language indicator (`Python`), depth selector (`beginner`, `intermediate`, `advanced`), and collapse/expand button.
- **CSS Architecture:** `variables.css` defines `#080808`/`#111111`/`#181818` monochrome tokens; `index.css` sets base typography and `:focus-visible`; `App.css` defines the 3-panel grid and responsive rules.

### 6.2 Backend Modules (`backend/`)
- **`main.py`:** Defines `/api/health`, `/api/analyze`, `/api/execute`, `/api/sessions`, `/api/sessions/<id>`, `/api/sessions/<id>/report`, `MAX_CONTENT_LENGTH = 64 * 1024`, and `FLASK_DEBUG` env toggle.
- **`database.py`:** Implements `initialize_database()`, `create_session()`, `get_all_sessions()`, `get_session_by_id()`, and `delete_session()` using `contextlib.closing` and parameterized `?` queries.
- **`code_executor.py`:** Implements `execute_python_code()` using `subprocess.Popen` (`shell=False`), `stdin` code delivery, bounded stream-reader threads (`MAX_STREAM_BYTES = 40_000`, `MAX_OUTPUT_CHARS = 10_000`), 5s timeout, and `docker rm -f` cleanup.
- **`report_generator.py`:** Implements `generate_debugging_report()` to produce the 14-section Markdown report with strict verification labels.

### 6.3 AI Modules (`ai/`)
- **`ai_service.py`:** Validates inputs (`MAX_CODE_LENGTH = 10_000`, `MAX_DESCRIPTION_LENGTH = 2_000`), loads `.env`, calls `client.models.generate_content()`, and redacts `api_key` with `[REDACTED]`.
- **`prompts.py`:** Defines `build_analysis_prompt()` enforcing the 8-section beginner tutoring structure.
- **`skills.py`:** Centralizes `SKILLS` (`syntax`, `runtime`, `logical`, `explanation`), `validate_skills()`, and `format_skills_for_prompt()`.

---

## CHAPTER 7 — ARTIFICIAL INTELLIGENCE AND PROMPT ENGINEERING

### 7.1 Gemini Integration
`ai_service.py` reads `GEMINI_API_KEY` and `GEMINI_MODEL` (`gemini-4-hydrogen` in `.env`) on the server only. Errors from `google.genai.errors.APIError` are mapped to safe `AIServiceError` categories (`quota_error`, `auth_error`, `model_error`, `api_error`) with credentials redacted.

### 7.2–7.4 Skills, Learning Levels & Prompt Construction
- **Four Skills:** `syntax` (Syntax Debugging), `runtime` (Runtime Debugging), `logical` (Logical Debugging), `explanation` (Code Explanation).
- **Three Levels:** `beginner`, `intermediate`, `advanced`.
- **8-Part Structure:** 1. Error Type, 2. What Happened?, 3. Why Did It Happen?, 4. Where Is the Issue?, 5. Evidence, 6. Suggested Correction, 7. Explanation of the Correction, 8. Prevention Tips.

### 7.5 Prompt Version Experiments
Three distinct prompt versions were created and evaluated **live** against `syntax_error_sample.py`, `runtime_error_sample.py`, and `logical_error_sample.py` (`docs/SUBMISSION/PROMPT_VERSIONS/`):
- **Version 1 (Basic Error Explanation):** Concise 5-point summary (~1,448–1,586 chars).
- **Version 2 (Step-by-Step Debugging Tutor):** Narrative 6-point walkthrough (~2,541–3,426 chars).
- **Version 3 (Evidence-Based Debugging Assistant):** Structured 8-part diagnosis grounded in observed Docker `stdout`/`stderr`/`exit_code` (~2,102–2,886 chars).

### 7.6 AI Limitations
Subject to Gemini API availability, free-tier rate limits (`429 RESOURCE_EXHAUSTED` / `503 UNAVAILABLE` observed during rapid bursts), potential hallucinations, and the requirement for manual execution verification.

---

## CHAPTER 8 — DOCKER-BASED CODE EXECUTION

### 8.1–8.3 Isolation & Security Flags (`backend/code_executor.py`)
Student code never runs on the Flask host. Every `Test code` click runs `python -` via `stdin` inside a fresh `python:3.12-slim` container with:

| Flag / Control | Purpose |
| :--- | :--- |
| `--rm` & `--name debuglab-exec-<uuid>` | Unique container per run, auto-removed on exit |
| `--network none` | Disables all container networking |
| `--user 65534:65534` | Runs as unprivileged `nobody` user |
| `--cap-drop ALL` & `--security-opt no-new-privileges` | Drops Linux capabilities and blocks privilege escalation |
| `--read-only` & `--tmpfs /tmp:rw,noexec,nosuid,size=16m` | Read-only root FS with non-executable 16 MB `/tmp` |
| `--cpus 0.5`, `--memory 128m`, `--memory-swap 128m`, `--pids-limit 64` | Prevents CPU, RAM, and fork-bomb exhaustion |
| `timeout=5`s + `docker rm -f` | Kills runaway loops and cleans up orphaned containers |
| `Popen` + bounded stream readers (`MAX_OUTPUT_CHARS = 10_000`) | Bounds retained stdout/stderr memory during execution (`SEC-05` fixed) |

---

## CHAPTER 9 — DATABASE AND SESSION MANAGEMENT

SQLite stores sessions in `data/debuglab.db` (excluded by `.gitignore`). Table `debugging_sessions`:

| Column | Type | Constraints |
| :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` |
| `title` | `TEXT` | `NOT NULL` |
| `code` | `TEXT` | `NOT NULL` |
| `problem_description` | `TEXT` | `NOT NULL` |
| `enabled_skills` | `TEXT` | `NOT NULL` (JSON array) |
| `learning_level` | `TEXT` | `NOT NULL` |
| `analysis` | `TEXT` | `NOT NULL` |
| `created_at` | `TEXT` | `NOT NULL` (UTC ISO-8601) |

All queries use parameterized `?` placeholders. Sessions are saved only after successful AI analysis.

---

## CHAPTER 10 — API DOCUMENTATION

| Method & Route | Purpose | Success Response (`200`) |
| :--- | :--- | :--- |
| `GET /api/health` | Health check | `{"status": "ok", "message": "Backend is running"}` |
| `POST /api/analyze` | Validate & run Gemini analysis + save session | `{"success": true, "analysis": "...", "session_id": 1, "session": {...}}` |
| `POST /api/execute` | Run Python code in Docker | `{"success": true, "execution": {"status", "stdout", "stderr", "exit_code"}}` |
| `GET /api/sessions` | List saved sessions (newest first) | `{"success": true, "sessions": [...]}` |
| `GET /api/sessions/<id>` | Retrieve single session (`404` if missing) | `{"success": true, "session": {...}}` |
| `DELETE /api/sessions/<id>` | Delete session (`404` if missing) | `{"success": true, "deleted_id": 1}` |
| `GET/POST /api/sessions/<id>/report` | Generate 14-section Markdown report | `{"success": true, "filename": "...", "report": "..."}` |

Error responses use `{"success": false, "error": {"code": "...", "message": "..."}}` with `400`, `404`, `413`, `429`, `500`, `502`, or `503`.

---

## CHAPTER 11 — USER INTERFACE AND USER WORKFLOWS

### 11.1 Three-Panel Interface
1. **Left Panel (`NavigationPanel.jsx`):** `New debugging session`, `Current session`, and `CHAT HISTORY` list with restore and delete buttons.
2. **Centre Panel (`MainWorkspace.jsx`):** CodeMirror 6 editor (`main.py`), problem description textarea, **Test code** and **Analyze code** buttons, separate `Execution Output` card (with pre-run empty state), and `AI Debugging Explanation` card (with `"Suggestion only — not executed or verified"` badge and **Export report** button).
3. **Right Panel (`AIControlPanel.jsx`):** 4 skill checkboxes, Python language indicator, learning-level dropdown (`beginner`, `intermediate`, `advanced`), and collapse/expand button.

### 11.2–11.4 Monochrome Design & Responsive Behavior
- Colors from `variables.css`: `#080808` primary, `#111111` secondary, `#181818` panel, `#FFFFFF` primary text, `#C4C4C4` secondary, `#858585` muted, `#303030` border.
- Responsive breakpoints in `App.css`: `<= 1100px` (narrower sidebars), `<= 850px` (`.ai-control-panel` stacks cleanly below the workspace instead of hiding), `<= 600px` (single-column layout with wrapped composer actions).
- **Placeholders:** Application screenshots (`Figures 13–25`) are listed in `screenshots/SCREENSHOT_PLACEHOLDERS.md` for manual capture during live browser demonstration.

---

## CHAPTER 12 — TESTING AND QUALITY ASSURANCE

### 12.1–12.4 Automated & Live Test Results

| Check | Command | Observed Result |
| :--- | :--- | :--- |
| **Python Compilation** | `.venv/bin/python -m compileall -q backend ai tests` | Exited `0` |
| **Backend `unittest`** | `.venv/bin/python -m unittest discover -s tests/backend -v` | **40 tests passed in 0.070s (`OK`)** (`test_skills`: 6, `test_database`: 5, `test_code_executor`: 8, `test_api`: 13, `test_integration`: 5, `test_report`: 3) |
| **Frontend Vitest** | `npm --prefix frontend run test:run` | **1 file, 9 tests passed in 1.30s** |
| **ESLint** | `npm --prefix frontend run lint` | `0` errors, `0` warnings |
| **Vite Production Build** | `npm --prefix frontend run build` | Succeeded in `302ms` |
| **Dependency Audit** | `npm --prefix frontend audit --omit=dev` | `found 0 vulnerabilities` |
| **Live Startup** | Flask (`:5001`) + Vite (`:5173`) | Both `/api/health` endpoints returned `{"status":"ok"}`, Vite returned HTTP `200` |
| **Live Docker Bounded Output** | `execute_python_code('print("A" * 50000)')` | `status=completed`, `len=10023`, `truncated=True`, `0` leftover containers |

### 12.5 Five Formal College Test Cases (`TC-01`–`TC-05`)

| Test ID | Input | Observed Live Result | Status |
| :--- | :--- | :--- | :--- |
| **TC-01** | `examples/syntax_error_sample.py` | Docker: `error` (`exit=1`, `SyntaxError`); Gemini: explained missing `)`; Fixed: `Hello, DebugLab` (`exit=0`) | **PASS** |
| **TC-02** | `examples/runtime_error_sample.py` | Docker: `error` (`exit=1`, `ZeroDivisionError`); Gemini: explained empty list; Fixed: `Average: 0` (`exit=0`) | **PASS** |
| **TC-03** | `examples/logical_error_sample.py` | Docker: `completed` (`exit=0`, `20.0`); Gemini: diagnosed `a + b / 2` precedence; Fixed: `15.0` (`exit=0`) | **PASS** |
| **TC-04** | `examples/working_program_sample.py` | Docker: `completed` (`exit=0`, `5! = 120`) | **PASS** |
| **TC-05** | `import time; time.sleep(10)` (2s timeout) | Docker: `timeout` (`exit=None`), `0` leftover containers | **PASS** |

### 12.6 Testing Limitations
Automated `unittest` and `Vitest` suites mock Gemini/Docker/fetch to avoid consuming API quota on routine runs. Live Gemini and live Docker verification were executed separately. Manual browser screenshot capture remains for the user.

---

## CHAPTER 13 — SECURITY AND RELIABILITY

### 13.1 Implemented Safeguards & Audit Findings (`SEC-01`–`SEC-06`)

| ID | Severity | Component | Finding & Status |
| :--- | :--- | :--- | :--- |
| **SEC-01** | Medium | `backend/main.py` | **Fixed:** Added `MAX_CONTENT_LENGTH = 64 * 1024` (64 KB) + `413` handler |
| **SEC-02** | Medium | `ai/ai_service.py` | **Fixed:** Added `MAX_CODE_LENGTH = 10_000` and `MAX_DESCRIPTION_LENGTH = 2_000` |
| **SEC-03** | Low | `AppLayout.jsx` | **Fixed:** Added `workspaceKey` to reset stale execution output on session switch |
| **SEC-04** | Low | `backend/main.py` | **Fixed:** Replaced hardcoded `debug=True` with env-driven `FLASK_DEBUG` |
| **SEC-05** | Low | `backend/code_executor.py` | **Fixed:** Replaced `subprocess.run` buffering with `Popen` + bounded stream readers (`MAX_STREAM_BYTES = 40_000`) |
| **SEC-06** | Info | System-wide | **Documented:** Single-user local design (no auth/rate limiting; mutable `python:3.12-slim` tag) |

### 13.2–13.4 Security Evaluation & Secret Handling
Appropriate for local academic demonstration; not hardened for public multi-tenant deployment. `.env` is excluded by `.gitignore` and never printed or committed.

---

## CHAPTER 14 — DEVELOPMENT METHODOLOGY AND IMPLEMENTATION HISTORY

DebugLab was built incrementally across eleven verified stages:
- **Stage A:** Gemini AI integration (`ai_service.py`, `prompts.py`, live text generation).
- **Stage B:** Centralized 4-skill system (`ai/skills.py`).
- **Stage C:** Flask REST API (`POST /api/analyze`, `GET /api/health`).
- **Stage D:** React + CodeMirror + Markdown frontend integration.
- **Stage E:** SQLite session persistence (`backend/database.py`, `NavigationPanel.jsx`).
- **Stage F:** Docker-isolated Python execution (`backend/code_executor.py`, `POST /api/execute`).
- **Stage G:** Collapsible AI Control Centre, empty states, responsive CSS, accessibility.
- **Stage H:** Comprehensive testing (`examples/*.py`, `test_integration.py`).
- **Stage I:** Security & reliability audit (`SEC-01`–`SEC-06`).
- **Stage J:** `README.md`, SVG architecture diagram, academic report, DOCX.
- **Stage K & College Submission:** Bounded output (`SEC-05`), automated Markdown report (`report_generator.py`), and `docs/SUBMISSION/` package.

---

## CHAPTER 15 — DEPLOYMENT AND EXECUTION GUIDE

### 15.1 Prerequisites
macOS Apple Silicon, Python 3.14 (`.venv`), Node.js & npm, Docker Desktop running with `python:3.12-slim`, and `.env` configured with `GEMINI_API_KEY` and `GEMINI_MODEL`.

### 15.2–15.4 Launch Commands
- **Terminal 1 (Backend on port `5001`):**
  ```bash
  cd ~/Desktop/AI-Debugging-Learning-System
  .venv/bin/python backend/main.py
  ```
- **Terminal 2 (Frontend on port `5173`):**
  ```bash
  cd ~/Desktop/AI-Debugging-Learning-System
  npm --prefix frontend run dev
  ```
- **Browser:** Open `http://localhost:5173`.

### 15.5 Operational Notes
Port `5001` avoids macOS Control Center on port `5000`. Vite proxies `/api/*` to `127.0.0.1:5001`. Docker Desktop must be running for **Test code**.

---

## CHAPTER 16 — COLLEGE SUBMISSION REQUIREMENTS

All seven college requirements are addressed in `docs/SUBMISSION/`:
1. **Req 1 (Working AI Debugging Assistant):** Verified via Flask + Vite + Gemini + Docker + SQLite.
2. **Req 2 (Three Error Programs):** `examples/syntax_error_sample.py`, `runtime_error_sample.py`, `logical_error_sample.py` (+ `working_program_sample.py`).
3. **Req 3 (Original, Explanations & Corrected Code):** `docs/SUBMISSION/DEMONSTRATIONS/*.md`.
4. **Req 4 (Three Prompt Versions):** `docs/SUBMISSION/PROMPT_VERSIONS/prompt_version_{1,2,3}.md` and `prompt_comparison.md`.
5. **Req 5 (Five Test Cases with Evidence):** `docs/SUBMISSION/TESTING/test_cases.md` and `test_results.md`.
6. **Req 6 (Automated Debugging Report):** `backend/report_generator.py`, `/api/sessions/<id>/report`, **Export report** UI button, and `docs/SUBMISSION/REPORT_SAMPLES/sample_debugging_report.md`.
7. **Req 7 (Final Demonstration & Viva):** `docs/SUBMISSION/DEMONSTRATION/demo_guide.md` and `viva_preparation.md`.

---

## CHAPTER 17 — PROJECT RESULTS AND DISCUSSION

DebugLab successfully delivers all planned core capabilities: 4-skill / 3-level Gemini tutoring, isolated Docker execution, SQLite persistence, automated Markdown report export, and a monochrome dark UI, backed by `40` backend tests, `9` frontend tests, live Docker runs, and live Gemini evaluations. Automated suites use mocks for speed and quota conservation, while live services were verified separately.

---

## CHAPTER 18 — LIMITATIONS AND FUTURE SCOPE

### Limitations
- Single-user local architecture (no authentication or per-IP rate limiting).
- Requires internet + Gemini quota for AI analysis and Docker Desktop for `Test code`.
- Mutable `python:3.12-slim` tag (`SEC-06`).
- Browser screenshots (`Figures 13–25`) remain to be captured manually during demonstration.

### Future Scope
- Multi-language Docker runners (C, C++, Java).
- User authentication, role-based access, and rate limiting.
- Learning analytics dashboard and step-by-step variable trace visualization.

---

## CHAPTER 19 — CONCLUSION

DebugLab demonstrates that AI-assisted programming tools can be designed to teach rather than merely replace student effort. By combining structured eight-part Gemini explanations, explicit Docker-isolated execution, SQLite session history, and automated debugging reports, DebugLab provides beginner programmers with a safe, transparent workflow to understand *why* code fails and *how* to reason toward verified solutions.

---

## CHAPTER 20 — REFERENCES AND APPENDICES

### References
1. Google AI for Developers — Gemini API & `google-genai` Python SDK: https://ai.google.dev/gemini-api/docs
2. Pallets Projects — Flask 3.1 Documentation: https://flask.palletsprojects.com/
3. Meta Open Source — React 19 Documentation: https://react.dev/
4. Vite — Frontend Tooling Documentation: https://vite.dev/
5. CodeMirror 6 — Code Editor Documentation: https://codemirror.net/
6. Python `sqlite3` Standard Library Documentation: https://docs.python.org/3/library/sqlite3.html
7. Docker Inc. — Docker Engine Security Reference: https://docs.docker.com/engine/security/
8. Vitest & Testing Library Documentation: https://vitest.dev/ and https://testing-library.com/

### Appendices Index (A–K)
- **Appendix A — Directory Structure:** `ai/`, `backend/`, `frontend/src/`, `tests/backend/`, `examples/`, `docs/SUBMISSION/`, `docs/PROJECT_DOCUMENTATION/`.
- **Appendix B — API Reference:** `docs/PROJECT_DOCUMENTATION/appendices/API_AND_SCHEMA_REFERENCE.md`.
- **Appendix C — Database Schema:** Table `debugging_sessions` in `data/debuglab.db` (Chapter 9).
- **Appendix D — AI Skills:** `syntax`, `runtime`, `logical`, `explanation` (`ai/skills.py`).
- **Appendix E — Docker Flags:** Chapter 8 Table 8.1 (`backend/code_executor.py`).
- **Appendix F — Test-Case Matrix:** `docs/SUBMISSION/TESTING/test_cases.md`.
- **Appendix G — Sample Demonstrations:** `docs/SUBMISSION/DEMONSTRATIONS/*.md`.
- **Appendix H — Prompt Experiments:** `docs/SUBMISSION/PROMPT_VERSIONS/*.md`.
- **Appendix I — Screenshot Index:** `docs/PROJECT_DOCUMENTATION/screenshots/SCREENSHOT_PLACEHOLDERS.md`.
- **Appendix J — Launch Instructions:** Chapter 15.
- **Appendix K — Glossary & Abbreviations:** Front Matter Section I.
