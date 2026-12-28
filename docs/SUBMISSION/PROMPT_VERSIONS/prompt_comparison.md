# Prompt Versions Comparison (Live Gemini Evaluation)

All three prompt versions were evaluated live against the same three Python error programs (`examples/syntax_error_sample.py`, `examples/runtime_error_sample.py`, `examples/logical_error_sample.py`) using the configured Gemini model (`gemini-4-hydrogen`).

## Comparison Summary

| Criterion | Prompt Version 1 (Basic Error Explanation) | Prompt Version 2 (Step-by-Step Debugging Tutor) | Prompt Version 3 (Evidence-Based Debugging Assistant) |
| :--- | :--- | :--- | :--- |
| **Accuracy of Diagnosis** | High — correctly identified `SyntaxError`, `ZeroDivisionError`, and operator precedence. | High — correctly identified all three errors and traced execution step-by-step. | High — grounded diagnosis directly in observed `exit_code`, `stdout`, and `stderr`. |
| **Clarity** | Very concise and direct (`~1,448–1,586` chars). | Narrative walkthrough (`~2,541–3,426` chars); more verbose. | Structured 8-section format (`~2,102–2,886` chars); easy to scan. |
| **Beginner Friendliness** | Good for quick fixes, less conceptual depth. | Highest pedagogical tone ("Let's walk through this bug step by step!"). | Clear, structured, and separates expected vs. actual behavior. |
| **Explanation Depth** | Moderate — covers what happened and why, skips prevention tips. | High — explains underlying Python concepts and prevention. | High — covers root cause, expected vs. actual, reasoning, and prevention. |
| **Evidence Quality** | References code lines only. | References code lines and mental trace. | Highest — explicitly cites observed Docker `stdout`/`stderr` and `exit_code`. |
| **Usefulness of Correction** | Provides working corrected code and explanation. | Provides working corrected code + prevention tips. | Provides working corrected code + explicit verification status. |
| **Consistency of Output** | Consistent 5-point structure. | Consistent 6-point tutoring walkthrough. | Consistent 8-point diagnostic report structure. |

## Production Prompt Note
The production application uses `build_analysis_prompt()` in `ai/prompts.py`, which combines the beginner-friendly tutoring of Version 2 with the structured 8-section clarity of Version 3, while forbidding the AI from claiming to have executed code. The three prompt versions above are documented as academic experiments without complicating the production UI.
