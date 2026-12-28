"""
Automated Markdown debugging report generator for DebugLab.

Builds a structured debugging report from an existing SQLite session
and optional Docker execution result without inventing unverified results.
"""

import re


def _extract_section(analysis_text, number_prefix):
    """Extract a numbered section (e.g. '1.' .. '8.') from Gemini output."""
    if not analysis_text:
        return ""

    pattern = rf"(?ms)^\s*(?:#+\s*)?(?:\*\*)?{re.escape(number_prefix)}\s+[^\n]*\n(.*?)(?=^\s*(?:#+\s*)?(?:\*\*)?\d+\.\s|\Z)"
    match = re.search(pattern, analysis_text)
    return match.group(1).strip() if match else ""


def _determine_verification_status(execution_result):
    """Return an accurate status label based strictly on observed execution."""
    if not isinstance(execution_result, dict):
        return "AI suggestion generated — Execution not performed"

    status = execution_result.get("status")
    exit_code = execution_result.get("exit_code")
    if status == "completed":
        return f"Execution succeeded (exit code {exit_code if exit_code is not None else 0})"
    if status == "error":
        return f"Execution failed (exit code {exit_code if exit_code is not None else 1})"
    if status == "timeout":
        return "Execution failed — Timed out"
    return "AI suggestion generated — Execution not performed"


def generate_debugging_report(session, execution_result=None):
    """Generate a structured 14-section Markdown debugging report."""
    session_id = session.get("id", "N/A")
    title = session.get("title", "Debugging Session")
    created_at = session.get("created_at", "Unknown")
    problem_description = session.get("problem_description") or "No problem description provided."
    code = session.get("code", "")
    enabled_skills = ", ".join(session.get("enabled_skills") or []) or "None"
    learning_level = session.get("learning_level", "beginner")
    analysis = session.get("analysis", "")

    error_classification = _extract_section(analysis, "1.") or "See AI-Generated Explanation below."
    root_cause = _extract_section(analysis, "3.") or "See AI-Generated Explanation below."
    suggested_correction = _extract_section(analysis, "6.") or "See AI-Generated Explanation below."
    correction_explanation = _extract_section(analysis, "7.") or "See AI-Generated Explanation below."
    prevention_tips = _extract_section(analysis, "8.") or "See AI-Generated Explanation below."

    verification_status = _determine_verification_status(execution_result)

    if isinstance(execution_result, dict):
        stdout = execution_result.get("stdout", "") or "(empty)"
        stderr = execution_result.get("stderr", "") or "(empty)"
        exec_block = (
            f"- **Status:** {execution_result.get('status')}\n"
            f"- **Exit Code:** {execution_result.get('exit_code')}\n\n"
            f"**Standard Output:**\n```text\n{stdout}\n```\n\n"
            f"**Standard Error:**\n```text\n{stderr}\n```"
        )
        error_details = stderr if stderr != "(empty)" else stdout
    else:
        exec_block = "Execution not performed for this report."
        error_details = "Execution not performed."

    return f"""# DebugLab — Automated Debugging Report

## 1. Report Title
{title}

## 2. Session ID
`{session_id}`

## 3. Date and Time (UTC)
`{created_at}`

## 4. Problem Description
{problem_description}

- **Enabled Skills:** `{enabled_skills}`
- **Learning Level:** `{learning_level}`

## 5. Original Source Code
```python
{code}
```

## 6. Error Classification
{error_classification}

## 7. Error Details / Observed Output
```text
{error_details}
```

## 8. AI-Generated Explanation
{analysis}

## 9. Root Cause
{root_cause}

## 10. Suggested Corrected Code
{suggested_correction}

## 11. Explanation of the Correction
{correction_explanation}

## 12. Execution Result
{exec_block}

## 13. Verification Status
**{verification_status}**

*(Note: AI-generated corrections are suggestions only and are never executed automatically.)*

## 14. Prevention Recommendations
{prevention_tips}
"""
