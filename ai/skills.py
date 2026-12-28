"""
Debugging skill definitions and helpers for DebugLab.

This module centralizes the debugging capabilities that students can
enable in the AI Control Centre and ensures only valid skills are
passed to the prompt and AI service layers.
"""


SKILLS = {
    "syntax": {
        "id": "syntax",
        "name": "Syntax Debugging",
        "description": (
            "Identify Python syntax errors, explain incorrect syntax, "
            "and help students understand Python syntax rules."
        ),
    },
    "runtime": {
        "id": "runtime",
        "name": "Runtime Debugging",
        "description": (
            "Explain errors that occur while a program runs, identify the "
            "likely cause, and explain the relevant Python concept."
        ),
    },
    "logical": {
        "id": "logical",
        "name": "Logical Debugging",
        "description": (
            "Identify potential logical mistakes, compare intended behavior "
            "with the actual code, and ask clarifying questions if the "
            "intended behavior is unclear."
        ),
    },
    "explanation": {
        "id": "explanation",
        "name": "Code Explanation",
        "description": (
            "Explain what the submitted code does, break down important "
            "sections, and explain programming concepts in beginner-friendly "
            "language."
        ),
    },
}


def get_all_skills():
    """Return a list of all supported skill definitions."""
    return [dict(skill) for skill in SKILLS.values()]


def get_default_skill_ids():
    """Return the default list of enabled skill identifiers."""
    return list(SKILLS.keys())


def get_skill(skill_id):
    """Return a single skill definition by ID, or None if not found."""
    if not isinstance(skill_id, str):
        return None
    normalized_id = skill_id.strip().lower()
    skill = SKILLS.get(normalized_id)
    return dict(skill) if skill else None


def validate_skills(selected_skills, allow_empty=False):
    """
    Validate and normalize a collection of selected skill IDs.

    Returns a deduplicated list of valid skill IDs in selection order.
    Raises ValueError for invalid types, unknown skill IDs, or empty
    selections when allow_empty is False.
    """
    if selected_skills is None:
        if allow_empty:
            return []
        raise ValueError("At least one debugging skill must be selected.")

    if not isinstance(selected_skills, (list, tuple, set)):
        raise ValueError("Enabled skills must be provided as a list of skill IDs.")

    valid_ids = []
    invalid_ids = []
    seen = set()

    for item in selected_skills:
        if not isinstance(item, str) or not item.strip():
            invalid_ids.append(repr(item))
            continue

        normalized = item.strip().lower()
        if normalized not in SKILLS:
            invalid_ids.append(item.strip())
            continue

        if normalized not in seen:
            seen.add(normalized)
            valid_ids.append(normalized)

    if invalid_ids:
        supported = ", ".join(SKILLS.keys())
        bad_list = ", ".join(invalid_ids)
        raise ValueError(
            f"Unsupported skill(s): {bad_list}. Supported skills are: {supported}."
        )

    if not valid_ids and not allow_empty:
        raise ValueError("At least one debugging skill must be selected.")

    return valid_ids


def get_enabled_skills(selected_skills, allow_empty=False):
    """
    Validate selected skill IDs and return their full skill definitions.
    """
    valid_ids = validate_skills(selected_skills, allow_empty=allow_empty)
    return [dict(SKILLS[skill_id]) for skill_id in valid_ids]


def format_skills_for_prompt(selected_skills, allow_empty=False):
    """
    Convert selected skill IDs into readable descriptions for build_analysis_prompt().
    """
    enabled = get_enabled_skills(selected_skills, allow_empty=allow_empty)
    return [f"{skill['name']} ({skill['description']})" for skill in enabled]
