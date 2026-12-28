# DebugLab — Viva Voce Preparation (Q&A)

**Q1. What problem does DebugLab solve?**  
Beginner programmers often get raw Python errors they don't understand, or they copy-paste fixes from chatbots without learning. DebugLab explains *what*, *why*, *where*, and *how to prevent* errors, while keeping AI suggestions separate from manual Docker code execution.

**Q2. Why did you use Flask on port 5001 instead of 5000?**  
On macOS, Control Center / AirPlay Receiver uses port `5000`. Using port `5001` avoids port conflicts, and Vite's dev server proxies `/api` requests from `5173` to `127.0.0.1:5001`.

**Q3. Why not run student Python code with `exec()` or `subprocess` directly on the Flask server?**  
Running untrusted code directly on the host exposes files, environment variables (like `GEMINI_API_KEY`), and the network. Running code inside `python:3.12-slim` Docker containers with `--network none`, `--user 65534:65534`, `--cap-drop ALL`, `--read-only`, `--memory 128m`, `--cpus 0.5`, `--pids-limit 64`, and a 5-second timeout isolates every run.

**Q4. Does DebugLab ever automatically execute AI-suggested fixes?**  
No. AI corrections are strictly labeled as suggestions. Code only runs when the student explicitly clicks **Test code**.

**Q5. How do you protect the Gemini API key?**  
`GEMINI_API_KEY` is stored only in `.env` (excluded by `.gitignore`), loaded only on the Python backend via `python-dotenv`, never sent to React, and scrubbed (`[REDACTED]`) from any error message.

**Q6. How do you prevent SQL injection in SQLite?**  
All SQL queries in `backend/database.py` use parameterized `?` placeholders (`cursor.execute("... WHERE id = ?", (session_id,))`) rather than string formatting.

**Q7. What are the 3 prompt versions and how do they differ?**  
Version 1 gives concise beginner explanations (5 points); Version 2 acts as a step-by-step tutor (6 points); Version 3 acts as an evidence-based assistant citing observed `stdout`/`stderr` and `exit_code` (8 points).

**Q8. What happens if Docker is not running or code has an infinite loop?**  
If Docker is unavailable, `backend/code_executor.py` returns a `503 DOCKER_UNAVAILABLE` error and never falls back to host execution. Infinite loops are stopped after 5 seconds, `docker rm -f` removes the container, and `status: "timeout"` is returned.

**Q9. How does the automated debugging report work?**  
`backend/report_generator.py` compiles the saved SQLite session and optional latest Docker execution result into a 14-section Markdown report (`POST /api/sessions/<id>/report`), accurately marking whether execution was not performed, failed, or succeeded.

**Q10. What are the main limitations and future scope?**  
Currently single-user local design (no login or rate limiting) and Python-only execution. Future enhancements include multi-language Docker runners (C, C++, Java), user authentication, and streaming byte-capped container output.
