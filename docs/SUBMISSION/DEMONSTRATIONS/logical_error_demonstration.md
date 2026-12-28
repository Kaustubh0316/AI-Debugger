# Demonstration C — Logical Error

## 1. Problem Description
Expected average of 10 and 20 to be 15.0, but it prints 20.0.

## 2. Original Code
```python
# Sample 3: Logical Error (off-by-one / wrong formula for average)
def calculate_average(a, b):
    # Bug: missing parentheses around (a + b)
    return a + b / 2


print("Average of 10 and 20:", calculate_average(10, 20))
```

## 3. Actual Error / Incorrect Output (Docker `python:3.12-slim`)
- **Status:** `completed`
- **Exit Code:** `0`
```text
Average of 10 and 20: 20.0
```

## 4. Error Classification
Logical Error (Operator Precedence)

## 5. AI-Generated Explanation, Root Cause & Suggested Correction
*(Generated live via `ai/ai_service.py` using `build_analysis_prompt()`; suggestions are never executed automatically.)*

### 1. ERROR TYPE
**Logical Error**  
The code runs without crashing or showing an error message, but it produces the wrong mathematical result compared to what you intended.

---

### 2. WHAT HAPPENED?
You wanted the function to find the average of two numbers (`10` and `20`), which should be `15.0`. Instead, the program only divided the second number (`20`) by `2` and then added the first number (`10`), resulting in `20.0`.

---

### 3. WHY DID IT HAPPEN?
This happened because of **operator precedence** (also known as the order of operations in math). 

In Python—just like in standard math—division (`/`) has a higher priority than addition (`+`). When Python sees `a + b / 2`, it automatically performs `b / 2` first, and then adds `a` to that result. To calculate an average, you need to add both numbers together *before* dividing by `2`.

---

### 4. WHERE IS THE ISSUE?
The issue is on **line 4**, inside the `calculate_average` function:
```python
return a + b / 2
```

---

### 5. EVIDENCE
Looking at line 4 of your code:
```python
return a + b / 2
```
When `a` is `10` and `b` is `20`, following Python's order of operations evaluates `20 / 2` first (which equals `10.0`) and then adds `10` (resulting in `20.0`). This matches the `20.0` output you observed instead of the expected `15.0`.

---

### 6. SUGGESTED CORRECTION
Update the `calculate_average` function to group the addition inside parentheses:

```python
def calculate_average(a, b):
    return (a + b) / 2
```

---

### 7. EXPLANATION OF THE CORRECTION
Adding parentheses around `(a + b)` tells Python to calculate the sum first, overriding the default order of operations. With `10` and `20`, Python will first add `10 + 20` to get `30`, and then divide `30 / 2` to return `15.0`.

---

### 8. PREVENTION TIPS
* **Use parentheses generously:** Even when you think you know the order of operations, adding parentheses makes your formulas easier to read and prevents accidental math mistakes.
* **Break formulas into steps:** If a calculation looks confusing on one line, split it up using clear variable names:
  ```python
  total = a + b
  return total / 2
  ```
* **Check with easy numbers:** Always test math functions with simple values (like `10` and `20`, or `0` and `10`) where you already know the exact answer in your head.

## 6. Corrected Code (Manually Tested)
```python
def calculate_average(a, b):
    return (a + b) / 2

print("Average of 10 and 20:", calculate_average(10, 20))
```

## 7. Manual Execution Verification (Docker `python:3.12-slim`)
- **Status:** `completed`
- **Exit Code:** `0`
```text
Average of 10 and 20: 15.0
```
