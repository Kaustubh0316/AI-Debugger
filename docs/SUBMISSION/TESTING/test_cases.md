# Formal Test Cases (`TC-01` – `TC-05`)

| Test ID | Test Name | Objective | Input Program | Expected Result |
| :--- | :--- | :--- | :--- | :--- |
| **TC-01** | Syntax Error | Verify Docker captures syntax errors, Gemini explains them, and corrected code runs manually. | `examples/syntax_error_sample.py` | Docker returns `status=error`, `exit_code=1`, `SyntaxError`; Gemini explains missing `)`; manual corrected code returns `Hello, DebugLab` (`exit_code=0`). |
| **TC-02** | Runtime Error | Verify Docker captures runtime exceptions, Gemini explains the cause, and corrected code runs manually. | `examples/runtime_error_sample.py` | Docker returns `status=error`, `exit_code=1`, `ZeroDivisionError`; Gemini explains empty list division; manual corrected code returns `Average: 0` (`exit_code=0`). |
| **TC-03** | Logical Error | Verify syntactically valid buggy code runs, produces wrong output, Gemini diagnoses logic, and corrected code fixes output. | `examples/logical_error_sample.py` | Docker returns `status=completed`, `exit_code=0`, `Average of 10 and 20: 20.0`; Gemini explains operator precedence; manual corrected code returns `15.0`. |
| **TC-04** | Correct Python Program | Verify valid Python executes cleanly in Docker and prints expected stdout. | `examples/working_program_sample.py` | Docker returns `status=completed`, `exit_code=0`, `5! = 120`, empty `stderr`. |
| **TC-05** | Execution Timeout | Verify infinite/long-running code terminates at timeout, reports `timeout`, and leaves no containers. | `import time\ntime.sleep(10)` (2s timeout) | Docker runner returns `status=timeout`, `exit_code=None`; `docker ps -a --filter "name=debuglab-exec-"` is empty. |
