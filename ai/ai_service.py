"""
Gemini AI service layer for DebugLab.

This module connects prompt templates from `ai/prompts.py` to the
official Google Gen AI Python SDK (`google-genai`). It keeps API
communication separate from prompt construction and handles errors
without exposing credentials.
"""

import os
from dotenv import load_dotenv
from google import genai
from google.genai import errors

from ai.prompts import build_analysis_prompt
from ai.skills import format_skills_for_prompt

MAX_CODE_LENGTH = 10_000
MAX_DESCRIPTION_LENGTH = 2_000


class AIServiceError(Exception):
    """Custom exception for safe, user-friendly AI service errors."""

    def __init__(self, message, category="ai_service_error"):
        super().__init__(message)
        self.category = category


def _load_config():
    """Load and validate Gemini configuration from environment variables."""
    # Load variables from .env if present (does not overwrite existing env vars).
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model_name = os.getenv("GEMINI_MODEL", "").strip()

    if not api_key:
        raise AIServiceError(
            "GEMINI_API_KEY is missing. Please set it in your .env file.",
            category="configuration",
        )

    if not model_name:
        raise AIServiceError(
            "GEMINI_MODEL is missing. Please set a model name in your .env file.",
            category="configuration",
        )

    return api_key, model_name


def _validate_inputs(code, problem_description, enabled_skills, learning_level):
    """Validate and normalize inputs before building the prompt."""
    if not isinstance(code, str) or not code.strip():
        raise AIServiceError(
            "Python code is required and cannot be empty.",
            category="validation",
        )
    if len(code) > MAX_CODE_LENGTH:
        raise AIServiceError(
            f"Python code exceeds maximum allowed length of {MAX_CODE_LENGTH} characters.",
            category="validation",
        )

    if problem_description is None:
        normalized_description = "No problem description provided."
    elif not isinstance(problem_description, str):
        raise AIServiceError(
            "Problem description must be a text string.",
            category="validation",
        )
    elif len(problem_description) > MAX_DESCRIPTION_LENGTH:
        raise AIServiceError(
            f"Problem description exceeds maximum allowed length of {MAX_DESCRIPTION_LENGTH} characters.",
            category="validation",
        )
    else:
        normalized_description = (
            problem_description.strip() or "No problem description provided."
        )

    try:
        normalized_skills = format_skills_for_prompt(
            enabled_skills, allow_empty=False
        )
    except ValueError as exc:
        raise AIServiceError(str(exc), category="validation") from exc

    if not isinstance(learning_level, str) or not learning_level.strip():
        raise AIServiceError(
            "Learning level must be a non-empty string.",
            category="validation",
        )

    return (
        code,
        normalized_description,
        normalized_skills,
        learning_level.strip(),
    )


def _format_api_error(exc, api_key):
    """Create a safe error message from a Gemini API error without leaking keys."""
    code = getattr(exc, "code", None)
    status = getattr(exc, "status", None)
    raw_message = getattr(exc, "message", None) or str(exc)

    # Ensure the API key can never appear in any returned message.
    safe_message = raw_message.replace(api_key, "[REDACTED]") if api_key else raw_message

    if code == 429 or (status and "RESOURCE_EXHAUSTED" in str(status)):
        return AIServiceError(
            f"Gemini API quota or rate limit exceeded ({status or code}): {safe_message}",
            category="quota_error",
        )

    if code in (401, 403):
        return AIServiceError(
            f"Gemini API authentication or permission error ({status or code}). "
            "Check that your API key is valid and active.",
            category="auth_error",
        )

    if code == 404 or (status and "NOT_FOUND" in str(status)):
        return AIServiceError(
            f"Configured Gemini model was not found or is unavailable ({status or code}): {safe_message}",
            category="model_error",
        )

    return AIServiceError(
        f"Gemini API request failed ({status or code or 'APIError'}): {safe_message}",
        category="api_error",
    )


def analyze_code(
    code,
    problem_description,
    enabled_skills,
    learning_level="beginner",
):
    """
    Analyze Python code using Gemini and return a beginner-friendly explanation.

    Raises AIServiceError on validation, configuration, or API failures.
    """
    # 1. Validate inputs.
    clean_code, clean_desc, clean_skills, clean_level = _validate_inputs(
        code, problem_description, enabled_skills, learning_level
    )

    # 2. Load API key and model name from environment.
    api_key, model_name = _load_config()

    # 3. Build the structured tutoring prompt.
    prompt = build_analysis_prompt(
        code=clean_code,
        problem_description=clean_desc,
        enabled_skills=clean_skills,
        learning_level=clean_level,
    )

    # 4. Initialize the official Gemini client and call generate_content.
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
    except errors.APIError as exc:
        raise _format_api_error(exc, api_key) from exc
    except Exception as exc:
        safe_detail = str(exc).replace(api_key, "[REDACTED]") if api_key else str(exc)
        raise AIServiceError(
            f"Unexpected error while communicating with Gemini: {safe_detail}",
            category="unexpected_error",
        ) from exc

    # 5. Extract and return the generated text.
    generated_text = getattr(response, "text", None)
    if not generated_text or not generated_text.strip():
        raise AIServiceError(
            "Gemini returned an empty response. Please try again.",
            category="empty_response",
        )

    return generated_text.strip()
