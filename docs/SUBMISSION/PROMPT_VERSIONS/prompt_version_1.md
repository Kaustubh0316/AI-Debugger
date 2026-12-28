# Prompt Version 1 — Basic Error Explanation

## Purpose
Straightforward beginner-friendly error identification and correction.

## Prompt Structure
```text
1. Identify the error.
2. Explain why it happened.
3. Identify the relevant code location.
4. Provide a suggested correction.
5. Explain the correction.
```

---

## Live Output — Syntax Error Sample

Here is a breakdown of the issue and how to fix it:

### 1. Identify the error
This is a **`SyntaxError`** caused by a missing closing parenthesis `)` (in newer versions of Python, the error message will say `SyntaxError: '(' was never closed`).

### 2. Explain why it happened
In Python, parentheses must always come in pairs: every opening parenthesis `(` needs a matching closing parenthesis `)`. When calling the `print()` function, you opened a parenthesis before `"Hello, "`, but forgot to close it at the end of the line. Because it wasn't closed, Python kept reading forward looking for the `)` and got confused when it ran into the `greet("DebugLab")` call.

### 3. Identify the relevant code location
The mistake is on **line 3** inside your `greet` function:
```python
    print("Hello, " + name
```
*(Note: Depending on your Python version, the error arrow might point to line 5 where `greet("DebugLab")` is, because that is where Python finally realizes the parenthesis was never closed.)*

### 4. Provide a suggested correction
Add a closing parenthesis `)` at the end of line 3:

```python
# Sample 1: Fixed
def greet(name):
    print("Hello, " + name)

greet("DebugLab")
```

### 5. Explain the correction
Adding `)` after `name` properly closes the `print(...)` function call. This tells Python that `"Hello, " + name` is the complete message you want to print, allowing it to move on and run `greet("DebugLab")` without errors. When you run this corrected code, it will output:
```text
Hello, DebugLab
```

---

## Live Output — Runtime Error Sample

Here is a breakdown of the issue and how to fix it:

### 1. Identify the error
The code raises a **`ZeroDivisionError`** (`ZeroDivisionError: division by zero`).

### 2. Explain why it happened
When you pass an empty list (`scores = []`) into the function, `sum(numbers)` evaluates to `0`, and `len(numbers)` also evaluates to `0`. Python then tries to calculate `0 / 0`. Because dividing any number by zero is mathematically undefined, Python stops the program and throws a `ZeroDivisionError`.

### 3. Identify the relevant code location
The crash occurs inside the `calculate_average` function on this line:
```python
return total / len(numbers)
```
It is triggered when `calculate_average(scores)` is called with `scores = []`.

### 4. Provide a suggested correction
You can add a conditional check at the start of the function to handle an empty list before performing any division:

```python
def calculate_average(numbers):
    if len(numbers) == 0:
        return 0
    total = sum(numbers)
    return total / len(numbers)


scores = []
print("Average:", calculate_average(scores))
```

### 5. Explain the correction
Adding `if len(numbers) == 0:` (you can also write this in Python as `if not numbers:`) checks whether the list is empty right away. If it is empty, the function immediately returns `0` and exits before reaching the division line. This safely avoids dividing by zero and prevents the crash. *(Note: Depending on your program's needs, you could also choose to return `None` instead of `0` if you want to distinguish an empty list from an actual average of `0`.)*

---

## Live Output — Logical Error Sample

### 1. Identify the error
This is a **logical error** (specifically, an order of operations mistake) in the formula used to calculate the average. The program runs without crashing, but produces the wrong result (`20.0` instead of `15.0`).

### 2. Explain why it happened
In Python, just like in standard math (PEMDAS/BODMAS), **division happens before addition**. 

When Python evaluates `a + b / 2` with `a = 10` and `b = 20`:
1. It performs the division first: `20 / 2`, which equals `10.0`.
2. It then performs the addition: <code>10 + 10.0</code>, which equals `20.0`.

Because there are no parentheses grouping `a + b` together, only `b` gets divided by `2`.

### 3. Identify the relevant code location
The issue is on the `return` line inside the `calculate_average` function:
```python
def calculate_average(a, b):
    # Bug: missing parentheses around (a + b)
    return a + b / 2  # <-- Problem is here
```

### 4. Provide a suggested correction
Wrap `a + b` in parentheses so the addition happens first:
```python
def calculate_average(a, b):
    return (a + b) / 2


print("Average of 10 and 20:", calculate_average(10, 20))
```

### 5. Explain the correction
In Python, operations inside parentheses `(...)` are always evaluated first. Changing `a + b / 2` to `(a + b) / 2` forces Python to:
1. Add `a` and `b` together first (`10 + 20 = 30`).
2. Divide that sum by `2` (`30 / 2 = 15.0`).

This produces the expected average of `15.0`.
