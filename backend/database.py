"""
SQLite database layer for DebugLab.

Stores debugging sessions (code, problem description, enabled skills,
learning level, AI analysis, and UTC timestamp) in a local SQLite database.
All queries use parameterized SQL to prevent SQL injection.
"""

from contextlib import closing
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sqlite3

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "debuglab.db"


class DatabaseError(Exception):
    """Safe database exception that hides raw SQL internals."""


def _resolve_db_path(db_path=None):
    """Resolve the SQLite database file path and ensure its directory exists."""
    target = db_path or os.getenv("DEBUGLAB_DB_PATH") or DEFAULT_DB_PATH
    path = Path(target)
    path.parent.mkdir(parents=True, exist_ok=True)
    return str(path)


def _get_connection(db_path=None):
    """Open a SQLite connection configured to return dictionary-like rows."""
    resolved_path = _resolve_db_path(db_path)
    conn = sqlite3.connect(resolved_path)
    conn.row_factory = sqlite3.Row
    return conn


def _derive_title(problem_description, code):
    """Create a short, readable title for a saved debugging session."""
    for source in (problem_description, code):
        if isinstance(source, str):
            for line in source.splitlines():
                cleaned = line.strip()
                if cleaned:
                    return cleaned[:50] + ("..." if len(cleaned) > 50 else "")
    return "Debugging session"


def _row_to_dict(row):
    """Convert a SQLite row into a JSON-ready dictionary."""
    try:
        skills = json.loads(row["enabled_skills"]) if row["enabled_skills"] else []
    except (TypeError, json.JSONDecodeError):
        skills = []

    return {
        "id": row["id"],
        "title": row["title"],
        "code": row["code"],
        "problem_description": row["problem_description"],
        "enabled_skills": skills,
        "learning_level": row["learning_level"],
        "analysis": row["analysis"],
        "created_at": row["created_at"],
    }


def initialize_database(db_path=None):
    """Create the debugging_sessions table if it does not already exist."""
    try:
        with closing(_get_connection(db_path)) as conn:
            with conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS debugging_sessions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        code TEXT NOT NULL,
                        problem_description TEXT NOT NULL,
                        enabled_skills TEXT NOT NULL,
                        learning_level TEXT NOT NULL,
                        analysis TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )
                    """
                )
    except sqlite3.Error as exc:
        raise DatabaseError("Failed to initialize the database.") from exc


def create_session(
    code,
    problem_description,
    enabled_skills,
    learning_level,
    analysis,
    title=None,
    db_path=None,
):
    """Save a completed debugging session and return the stored record."""
    initialize_database(db_path)

    session_title = (title or "").strip() or _derive_title(problem_description, code)
    skills_json = json.dumps(list(enabled_skills or []))
    created_at = datetime.now(timezone.utc).isoformat()

    try:
        with closing(_get_connection(db_path)) as conn:
            with conn:
                cursor = conn.execute(
                    """
                    INSERT INTO debugging_sessions (
                        title,
                        code,
                        problem_description,
                        enabled_skills,
                        learning_level,
                        analysis,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        session_title,
                        code,
                        problem_description or "",
                        skills_json,
                        learning_level,
                        analysis,
                        created_at,
                    ),
                )
                session_id = cursor.lastrowid
    except sqlite3.Error as exc:
        raise DatabaseError("Failed to save the debugging session.") from exc

    return get_session_by_id(session_id, db_path=db_path)


def get_all_sessions(db_path=None):
    """Return all saved debugging sessions, ordered newest first."""
    initialize_database(db_path)

    try:
        with closing(_get_connection(db_path)) as conn:
            rows = conn.execute(
                """
                SELECT
                    id,
                    title,
                    code,
                    problem_description,
                    enabled_skills,
                    learning_level,
                    analysis,
                    created_at
                FROM debugging_sessions
                ORDER BY id DESC
                """
            ).fetchall()
        return [_row_to_dict(row) for row in rows]
    except sqlite3.Error as exc:
        raise DatabaseError("Failed to retrieve debugging sessions.") from exc


def get_session_by_id(session_id, db_path=None):
    """Return a single debugging session by ID, or None if not found."""
    initialize_database(db_path)

    try:
        with closing(_get_connection(db_path)) as conn:
            row = conn.execute(
                """
                SELECT
                    id,
                    title,
                    code,
                    problem_description,
                    enabled_skills,
                    learning_level,
                    analysis,
                    created_at
                FROM debugging_sessions
                WHERE id = ?
                """,
                (session_id,),
            ).fetchone()
        return _row_to_dict(row) if row else None
    except sqlite3.Error as exc:
        raise DatabaseError("Failed to retrieve the debugging session.") from exc


def delete_session(session_id, db_path=None):
    """Delete a debugging session by ID. Returns True if deleted, False otherwise."""
    initialize_database(db_path)

    try:
        with closing(_get_connection(db_path)) as conn:
            with conn:
                cursor = conn.execute(
                    "DELETE FROM debugging_sessions WHERE id = ?",
                    (session_id,),
                )
                return cursor.rowcount > 0
    except sqlite3.Error as exc:
        raise DatabaseError("Failed to delete the debugging session.") from exc
