import os
from pathlib import Path
import sys

from dotenv import load_dotenv
from flask import Flask, jsonify, request

# Ensure the project root is on sys.path whether run via
# `python backend/main.py` or `python -m backend.main`.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Load backend environment variables (.env) including GEMINI_API_KEY and GEMINI_MODEL.
load_dotenv(PROJECT_ROOT / ".env")

from ai.ai_service import AIServiceError, analyze_code
from ai.skills import get_default_skill_ids, validate_skills
from backend.code_executor import CodeExecutionError, execute_python_code
from backend.database import (
    DatabaseError,
    create_session,
    delete_session,
    get_all_sessions,
    get_session_by_id,
    initialize_database,
)
from backend.report_generator import generate_debugging_report

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024  # 64 KB max HTTP request body


def _get_db_path():
    """Return the configured SQLite path (used by tests for temp DBs)."""
    return app.config.get("DATABASE_PATH")

SUPPORTED_LEARNING_LEVELS = ("beginner", "intermediate", "advanced")

AI_ERROR_STATUS_MAP = {
    "validation": (400, "INVALID_INPUT"),
    "configuration": (500, "AI_CONFIGURATION_ERROR"),
    "auth_error": (502, "AI_AUTH_ERROR"),
    "model_error": (502, "AI_MODEL_ERROR"),
    "quota_error": (429, "AI_QUOTA_EXCEEDED"),
    "api_error": (502, "AI_SERVICE_ERROR"),
    "empty_response": (502, "AI_SERVICE_ERROR"),
    "unexpected_error": (502, "AI_SERVICE_ERROR"),
}


def _error_response(code, message, status_code):
    """Build a consistent JSON error response."""
    return (
        jsonify(
            {
                "success": False,
                "error": {
                    "code": code,
                    "message": message,
                },
            }
        ),
        status_code,
    )


@app.errorhandler(413)
def handle_payload_too_large(_exc):
    return _error_response(
        "PAYLOAD_TOO_LARGE",
        "Request payload exceeds the maximum allowed size.",
        413,
    )


@app.get("/api/health")
def health_check():
    return jsonify({"status": "ok", "message": "Backend is running"}), 200


@app.post("/api/analyze")
def analyze():
    """Analyze submitted Python code using the AI service."""
    payload = request.get_json(silent=True)
    if not request.is_json or not isinstance(payload, dict):
        return _error_response(
            "INVALID_JSON",
            "Request body must be a valid JSON object.",
            400,
        )

    code = payload.get("code")
    if not isinstance(code, str) or not code.strip():
        return _error_response(
            "INVALID_INPUT",
            "Please provide valid Python code.",
            400,
        )

    if "problem_description" in payload:
        problem_description = payload["problem_description"]
        if not isinstance(problem_description, str):
            return _error_response(
                "INVALID_INPUT",
                "Problem description must be a text string.",
                400,
            )
    else:
        problem_description = ""

    raw_skills = (
        payload["enabled_skills"]
        if "enabled_skills" in payload
        else get_default_skill_ids()
    )
    try:
        enabled_skills = validate_skills(raw_skills, allow_empty=False)
    except ValueError as exc:
        return _error_response("INVALID_SKILLS", str(exc), 400)

    raw_level = payload.get("learning_level", "beginner")
    if not isinstance(raw_level, str) or not raw_level.strip():
        return _error_response(
            "UNSUPPORTED_LEARNING_LEVEL",
            "Learning level must be one of: beginner, intermediate, advanced.",
            400,
        )
    learning_level = raw_level.strip().lower()
    if learning_level not in SUPPORTED_LEARNING_LEVELS:
        return _error_response(
            "UNSUPPORTED_LEARNING_LEVEL",
            "Learning level must be one of: beginner, intermediate, advanced.",
            400,
        )

    try:
        analysis_text = analyze_code(
            code=code,
            problem_description=problem_description,
            enabled_skills=enabled_skills,
            learning_level=learning_level,
        )
    except AIServiceError as exc:
        status_code, error_code = AI_ERROR_STATUS_MAP.get(
            exc.category, (502, "AI_SERVICE_ERROR")
        )
        return _error_response(error_code, str(exc), status_code)
    except Exception:
        return _error_response(
            "INTERNAL_ERROR",
            "An unexpected server error occurred.",
            500,
        )

    try:
        saved_session = create_session(
            code=code,
            problem_description=problem_description,
            enabled_skills=enabled_skills,
            learning_level=learning_level,
            analysis=analysis_text,
            db_path=_get_db_path(),
        )
    except DatabaseError as exc:
        return _error_response("DATABASE_ERROR", str(exc), 500)

    return (
        jsonify(
            {
                "success": True,
                "analysis": analysis_text,
                "session_id": saved_session["id"],
                "session": saved_session,
            }
        ),
        200,
    )


@app.post("/api/execute")
def execute_code():
    """Execute submitted Python code in an isolated Docker container."""
    payload = request.get_json(silent=True)
    if not request.is_json or not isinstance(payload, dict):
        return _error_response(
            "INVALID_JSON",
            "Request body must be a valid JSON object.",
            400,
        )

    code = payload.get("code")
    if not isinstance(code, str) or not code.strip():
        return _error_response(
            "INVALID_INPUT",
            "Please provide valid Python code.",
            400,
        )

    try:
        execution_result = execute_python_code(code)
    except CodeExecutionError as exc:
        if exc.category == "validation":
            return _error_response("INVALID_INPUT", str(exc), 400)
        if exc.category == "docker_unavailable":
            return _error_response("DOCKER_UNAVAILABLE", str(exc), 503)
        return _error_response("EXECUTION_FAILED", str(exc), 500)
    except Exception:
        return _error_response(
            "INTERNAL_ERROR",
            "An unexpected server error occurred.",
            500,
        )

    return jsonify({"success": True, "execution": execution_result}), 200


@app.get("/api/sessions")
def list_sessions():
    """Return all saved debugging sessions ordered newest first."""
    try:
        sessions = get_all_sessions(db_path=_get_db_path())
    except DatabaseError as exc:
        return _error_response("DATABASE_ERROR", str(exc), 500)

    return jsonify({"success": True, "sessions": sessions}), 200


@app.get("/api/sessions/<int:session_id>")
def get_session(session_id):
    """Return a single saved debugging session by ID."""
    try:
        session = get_session_by_id(session_id, db_path=_get_db_path())
    except DatabaseError as exc:
        return _error_response("DATABASE_ERROR", str(exc), 500)

    if session is None:
        return _error_response(
            "SESSION_NOT_FOUND",
            "Debugging session not found.",
            404,
        )

    return jsonify({"success": True, "session": session}), 200


@app.delete("/api/sessions/<int:session_id>")
def remove_session(session_id):
    """Delete a saved debugging session by ID."""
    try:
        deleted = delete_session(session_id, db_path=_get_db_path())
    except DatabaseError as exc:
        return _error_response("DATABASE_ERROR", str(exc), 500)

    if not deleted:
        return _error_response(
            "SESSION_NOT_FOUND",
            "Debugging session not found.",
            404,
        )

    return jsonify({"success": True, "deleted_id": session_id}), 200


@app.route("/api/sessions/<int:session_id>/report", methods=["GET", "POST"])
def session_report(session_id):
    """Generate a structured Markdown debugging report for a saved session."""
    try:
        session = get_session_by_id(session_id, db_path=_get_db_path())
    except DatabaseError as exc:
        return _error_response("DATABASE_ERROR", str(exc), 500)

    if session is None:
        return _error_response(
            "SESSION_NOT_FOUND",
            "Debugging session not found.",
            404,
        )

    execution_result = None
    if request.method == "POST":
        payload = request.get_json(silent=True)
        if isinstance(payload, dict) and isinstance(payload.get("execution"), dict):
            execution_result = payload["execution"]

    report_markdown = generate_debugging_report(session, execution_result=execution_result)
    return (
        jsonify(
            {
                "success": True,
                "filename": f"debuglab_report_session_{session_id}.md",
                "report": report_markdown,
            }
        ),
        200,
    )


if __name__ == "__main__":
    initialize_database(_get_db_path())
    debug_mode = os.getenv("FLASK_DEBUG", "false").strip().lower() == "true"
    app.run(host="127.0.0.1", port=5001, debug=debug_mode)
