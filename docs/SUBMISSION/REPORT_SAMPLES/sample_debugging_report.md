# DebugLab — Automated Debugging Report

## 1. Report Title
My calculate_average function crashes when scores is an empty list.

## 2. Session ID
`1`

## 3. Date and Time (UTC)
`2026-12-12T04:56:00+00:00`

## 4. Problem Description
My calculate_average function crashes when scores is an empty list.

- **Enabled Skills:** `runtime`
- **Learning Level:** `beginner`

## 5. Original Source Code
```python
# Sample 2: Runtime Error (ZeroDivisionError)
def calculate_average(numbers):
    total = sum(numbers)
    return total / len(numbers)


scores = []
print("Average:", calculate_average(scores))

```

## 6. Error Classification
**Runtime Error** (`ZeroDivisionError`)

This is a runtime error because the code is written with valid Python syntax, so Python starts running it, but it crashes while executing when it encounters an impossible operation (dividing by zero).

---

## 7. Error Details / Observed Output
```text
Traceback (most recent call last):
  File "<stdin>", line 8, in <module>
  File "<stdin>", line 4, in calculate_average
ZeroDivisionError: division by zero

```

## 8. AI-Generated Explanation
### 1. ERROR TYPE
**Runtime Error** (`ZeroDivisionError`)

This is a runtime error because the code is written with valid Python syntax, so Python starts running it, but it crashes while executing when it encounters an impossible operation (dividing by zero).

---

### 2. WHAT HAPPENED?
When `scores` is an empty list (`[]`), `calculate_average(scores)` tries to calculate the average by dividing the sum of the numbers by how many numbers are in the list. Because an empty list has `0` items, the function tries to divide by `0`, which causes Python to stop the program with a crash.

---

### 3. WHY DID IT HAPPEN?
In mathematics and in Python, **dividing by zero is not allowed**.

In your function:
- `sum(numbers)` returns `0` when `numbers` is `[]`.
- `len(numbers)` returns `0` when `numbers` is `[]`.
- When Python tries to evaluate `0 / 0`, it raises a `ZeroDivisionError` at runtime.

An empty list is an example of an **edge case**—an unusual or extreme input (like `0`, empty text, or an empty list) that can break code if the function assumes there is always at least one item.

---

### 4. WHERE IS THE ISSUE?
The crash happens on **Line 4**:
```python
    return total / len(numbers)
```
It is triggered when **Line 8** calls `calculate_average(scores)` while `scores` is set to an empty list `[]` on **Line 7**.

---

### 5. EVIDENCE
From your submitted code:
- **Line 7:** `scores = []` sets `scores` to an empty list.
- **Line 8:** `print("Average:", calculate_average(scores))` passes that empty list into `calculate_average`.
- **Line 3–4:**
```python
    total = sum(numbers)
    return total / len(numbers)
```
Here, `len([])` is `0`, so the expression `total / len(numbers)` attempts to divide by `0`.

---

### 6. SUGGESTED CORRECTION
You can add a check at the start of `calculate_average` to handle an empty list before doing any division (note: this correction has not been tested by running it):

```python
def calculate_average(numbers):
    if len(numbers) == 0:
        return 0

    total = sum(numbers)
    return total / len(numbers)


scores = []
print("Average:", calculate_average(scores))
```

*(Note: If you would prefer the function to return `None` or show a message like `"No scores"` when the list is empty, you can replace `return 0` with whatever fits your program best.)*

---

### 7. EXPLANATION OF THE CORRECTION
- **`if len(numbers) == 0:`** checks whether the list is empty before performing the division.
- **`return 0`** immediately exits the function and sends back `0` as a safe fallback value.
- Because the function returns early when the list is empty, Python never reaches `total / len(numbers)` when `len(numbers)` is `0`, preventing the `ZeroDivisionError`.

---

### 8. PREVENTION TIPS
- **Check before you divide:** Whenever your code uses `/` (or `//` or `%`), ask yourself: *"Could the number on the right side ever be `0`?"* If yes, add an `if` statement to handle that case.
- **Test edge cases yourself:** When writing a function that works with lists, always think about what should happen if the list has `0` items, `1` item, or many items.
- **Use the error name as a clue:** Python runtime error names describe what went wrong—for example, `ZeroDivisionError` directly tells you that a division by zero occurred.

## 9. Root Cause
In mathematics and in Python, **dividing by zero is not allowed**.

In your function:
- `sum(numbers)` returns `0` when `numbers` is `[]`.
- `len(numbers)` returns `0` when `numbers` is `[]`.
- When Python tries to evaluate `0 / 0`, it raises a `ZeroDivisionError` at runtime.

An empty list is an example of an **edge case**—an unusual or extreme input (like `0`, empty text, or an empty list) that can break code if the function assumes there is always at least one item.

---

## 10. Suggested Corrected Code
You can add a check at the start of `calculate_average` to handle an empty list before doing any division (note: this correction has not been tested by running it):

```python
def calculate_average(numbers):
    if len(numbers) == 0:
        return 0

    total = sum(numbers)
    return total / len(numbers)


scores = []
print("Average:", calculate_average(scores))
```

*(Note: If you would prefer the function to return `None` or show a message like `"No scores"` when the list is empty, you can replace `return 0` with whatever fits your program best.)*

---

## 11. Explanation of the Correction
- **`if len(numbers) == 0:`** checks whether the list is empty before performing the division.
- **`return 0`** immediately exits the function and sends back `0` as a safe fallback value.
- Because the function returns early when the list is empty, Python never reaches `total / len(numbers)` when `len(numbers)` is `0`, preventing the `ZeroDivisionError`.

---

## 12. Execution Result
- **Status:** error
- **Exit Code:** 1

**Standard Output:**
```text
(empty)
```

**Standard Error:**
```text
Traceback (most recent call last):
  File "<stdin>", line 8, in <module>
  File "<stdin>", line 4, in calculate_average
ZeroDivisionError: division by zero

```

## 13. Verification Status
**Execution failed (exit code 1)**

*(Note: AI-generated corrections are suggestions only and are never executed automatically.)*

## 14. Prevention Recommendations
- **Check before you divide:** Whenever your code uses `/` (or `//` or `%`), ask yourself: *"Could the number on the right side ever be `0`?"* If yes, add an `if` statement to handle that case.
- **Test edge cases yourself:** When writing a function that works with lists, always think about what should happen if the list has `0` items, `1` item, or many items.
- **Use the error name as a clue:** Python runtime error names describe what went wrong—for example, `ZeroDivisionError` directly tells you that a division by zero occurred.
