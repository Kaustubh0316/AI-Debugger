# Prompt Version 3 — Evidence-Based Debugging Assistant

## Purpose
Structured 8-part diagnosis grounded in observed Docker execution output.

## Prompt Structure
```text
1. Error classification.
2. Relevant code evidence.
3. Root cause.
4. Expected vs actual behavior.
5. Suggested correction.
6. Reasoning behind the correction.
7. Verification status.
8. Prevention recommendations.
```

---

## Live Output — Syntax Error Sample

### 1. Error classification
**Compile-time / Parse-time Syntax Error** (`SyntaxError`: unclosed delimiter `'('`).

---

### 2. Relevant code evidence
- **Source (line 3):**
  ```python
  print("Hello, " + name
  ```
  There is an opening parenthesis `(` after `print`, with no matching closing parenthesis `)`.
- **Observed execution:**
  - `status=error`, `exit_code=1`, `stdout=''`
  - `stderr` points directly to line 3 under the `(` in `print(`:
    ```text
      File "<stdin>", line 3
        print("Hello, " + name
             ^
    SyntaxError: '(' was never closed
    ```

---

### 3. Root cause
Python requires every opening parenthesis `(` in a function call expression to have a matching closing parenthesis `)`. On line 3, `print("Hello, " + name` omits the closing `)`, causing Python's parser to fail while parsing the module before any code executes.

---

### 4. Expected vs actual behavior
- **Expected behavior:** The script parses without error, defines `greet`, executes `greet("DebugLab")`, prints `Hello, DebugLab` to `stdout`, and exits with code `0`.
- **Actual behavior:** Execution halts during parsing with `status=error`, `exit_code=1`, empty `stdout`, and `SyntaxError: '(' was never closed` on line 3.

---

### 5. Suggested correction
Add the missing closing parenthesis `)` at the end of line 3:

```python
# Sample 1: Syntax Error (missing closing parenthesis)
def greet(name):
    print("Hello, " + name)

greet("DebugLab")
```

---

### 6. Reasoning behind the correction
Appending `)` closes the argument list for `print(...)`, balancing the opening `(` on line 3. With valid syntax restored, Python can complete parsing and execute `greet("DebugLab")`.

---

### 7. Verification status
**Not yet verified by execution** (no runtime execution was performed on the corrected code in this session).  
To verify locally, run the updated script and confirm it exits with status `0` and prints `Hello, DebugLab`.

---

### 8. Prevention recommendations
- **Editor/IDE support:** Enable parenthesis auto-closing, rainbow/matching bracket highlighting, and inline syntax diagnostics (e.g., VS Code with Pylance).
- **Static linting/formatting:** Use tools like `ruff` or `flake8` in your editor or pre-commit hooks to flag syntax errors immediately as you type.
- **Pre-run syntax checks:** Run `python -m py_compile <script>.py` or execute unit tests in CI to catch syntax issues before deployment.

---

## Live Output — Runtime Error Sample

1. **Error classification**
   - **Runtime Error**: Unhandled `ZeroDivisionError` caused by an unguarded empty-collection edge case.

2. **Relevant code evidence**
   - Line 7: `scores = []` passes an empty list into `calculate_average`.
   - Line 8: `print("Average:", calculate_average(scores))` invokes the function with `numbers = []`.
   - Line 3: `total = sum(numbers)` evaluates to `0`.
   - Line 4: `return total / len(numbers)` evaluates `0 / 0`, matching the traceback:
     `File "<stdin>", line 4, in calculate_average` → `ZeroDivisionError: division by zero`.

3. **Root cause**
   - `calculate_average` assumes `numbers` contains at least one element and divides `total` by `len(numbers)` without checking if `numbers` is empty (`len(numbers) == 0`).

4. **Expected vs actual behavior**
   - **Expected**: The function handles an empty `scores` list gracefully according to the program's requirements (for example, returning a fallback like `0.0` or `None`, or raising an explicit validation error) rather than failing mid-calculation.
   - **Actual**: Execution terminates with `exit_code=1`, produces empty `stdout`, and prints a `ZeroDivisionError: division by zero` traceback to `stderr`.

5. **Suggested correction**
   Guard against an empty collection before dividing (choose the return value or explicit exception that matches your caller's expectations):

   ```python
   def calculate_average(numbers):
       if not numbers:
           return 0.0  # Alternative: return None, or raise ValueError("numbers cannot be empty")
       total = sum(numbers)
       return total / len(numbers)


   scores = []
   print("Average:", calculate_average(scores))
   ```

6. **Reasoning behind the correction**
   - Adding `if not numbers:` (equivalent to `if len(numbers) == 0:` for lists and other sized sequences already required by `len(numbers)`) intercepts the empty-list case before line 4 executes.
   - Because `total / len(numbers)` is never reached when `len(numbers)` is `0`, `ZeroDivisionError` cannot occur.

7. **Verification status**
   - **Not executed / unverified at runtime**: No code was run in this environment to test the updated snippet. Based on static inspection, `calculate_average([])` will short-circuit at `if not numbers:` and return `0.0`, while non-empty lists will follow the original `sum(numbers) / len(numbers)` path.

8. **Prevention recommendations**
   - **Test edge cases**: Add unit tests for empty inputs (`[]`), single-item lists (`[10]`), and mixed numeric types.
   - **Define and document contracts**: Specify in a docstring (and type annotations) what the function returns or raises when given an empty sequence.
   - **Consider standard library utilities**: `statistics.mean(numbers)` handles precision well and raises a descriptive `StatisticsError` on empty input if failing loudly is preferred over a default return value.

---

## Live Output — Logical Error Sample

### 1. Error classification
**Logical error** (operator precedence error). The program executes cleanly (`exit_code=0`, `stderr=''`) but computes an incorrect result.

### 2. Relevant code evidence
- Function definition:
  ```python
  def calculate_average(a, b):
      # Bug: missing parentheses around (a + b)
      return a + b / 2
  ```
- Function call:
  ```python
  print("Average of 10 and 20:", calculate_average(10, 20))
  ```
- Observed execution:
  `status=completed, exit_code=0, stdout='Average of 10 and 20: 20.0\n', stderr=''`

### 3. Root cause
In Python, division (`/`) has higher operator precedence than addition (`+`). As a result, `return a + b / 2` is evaluated as `a + (b / 2)` rather than `(a + b) / 2`. For `a = 10` and `b = 20`, Python computes `10 + (20 / 2)` = `10 + 10.0` = `20.0`.

### 4. Expected vs actual behavior
- **Expected behavior:** Prints `Average of 10 and 20: 15.0`.
- **Actual behavior:** Prints `Average of 10 and 20: 20.0` (with `exit_code=0` and empty `stderr`).

### 5. Suggested correction
Wrap `a + b` in parentheses so addition occurs before division:
```python
def calculate_average(a, b):
    return (a + b) / 2
```

### 6. Reasoning behind the correction
Parentheses override default operator precedence, ensuring the sum `a + b` (`10 + 20 = 30`) is evaluated first and then divided by `2`, yielding `30 / 2 = 15.0`.

### 7. Verification status
**Not yet verified by execution.** No code execution tool was run; the fix is derived from static inspection of the provided snippet and observed output.

### 8. Prevention recommendations
- **Explicit grouping:** Always use parentheses to make intended evaluation order unambiguous in multi-operator arithmetic expressions.
- **Unit tests with asymmetric inputs:** Write assertions using unequal arguments (e.g., `calculate_average(10, 20) == 15.0` and `calculate_average(0, 10) == 5.0`), since equal inputs such as `(10, 10)` would mask this bug (`10 + 10 / 2 == 15.0`).
- **Standard library functions:** Consider using `statistics.mean([a, b])` when appropriate to avoid hand-written formula mistakes.
