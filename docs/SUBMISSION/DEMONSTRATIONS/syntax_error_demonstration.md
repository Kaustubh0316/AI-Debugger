# Demonstration A — Syntax Error

## 1. Problem Description
I wrote a greet function but Python fails with a syntax error.

## 2. Original Code
```python
# Sample 1: Syntax Error (missing closing parenthesis)
def greet(name):
    print("Hello, " + name

greet("DebugLab")
```

## 3. Actual Error / Incorrect Output (Docker `python:3.12-slim`)
- **Status:** `error`
- **Exit Code:** `1`
```text
File "<stdin>", line 3
    print("Hello, " + name
         ^
SyntaxError: '(' was never closed
```

## 4. Error Classification
SyntaxError (Unclosed Parenthesis)

## 5. AI-Generated Explanation, Root Cause & Suggested Correction
*(Generated live via `ai/ai_service.py` using `build_analysis_prompt()`; suggestions are never executed automatically.)*

### 1. ERROR TYPE
**Syntax Error**

---

### 2. WHAT HAPPENED?
Your `print` statement is missing its closing parenthesis `)`. Because it was never closed, Python kept reading to the next line of code expecting to finish the `print` command, which caused it to get confused when it saw `greet("DebugLab")`.

---

### 3. WHY DID IT HAPPEN?
In Python, parentheses `(` and `)` must always come in matching pairs. When you call a function like `print(...)`, the opening `(` tells Python *"here come the inputs for this function,"* and the closing `)` tells Python *"the function call is finished."* 

If you leave out the closing `)`, Python assumes you are not done writing that line yet and keeps looking on the following lines to find the end of it.

---

### 4. WHERE IS THE ISSUE?
The missing parenthesis is at the end of **Line 3**:
```python
    print("Hello, " + name
```
*(Note: Because Python keeps looking forward for the missing `)`, Python's error message might actually point to **Line 5** (`greet("DebugLab")`) where it finally realizes something is wrong.)*

---

### 5. EVIDENCE
In your code:
- **Line 3:** `    print("Hello, " + name` starts with an opening `(` after `print`, but there is no `)` at the end of the line.
- **Line 5:** `greet("DebugLab")` begins a new statement while the `print(` from Line 3 is still open, which is not valid Python syntax.

---

### 6. SUGGESTED CORRECTION
Here is a possible corrected version of your code (note that I have not executed or tested this code):

```python
# Sample 1: Syntax Error (missing closing parenthesis)
def greet(name):
    print("Hello, " + name)

greet("DebugLab")
```

---

### 7. EXPLANATION OF THE CORRECTION
Adding `)` at the end of `print("Hello, " + name)` properly closes the `print` function call. Once that line is complete, Python knows the `greet` function definition is finished and can read `greet("DebugLab")` as a separate line that calls your function.

---

### 8. PREVENTION TIPS
* **Type pairs together:** Whenever you type an opening `(`, immediately type the closing `)` right after it, then move your cursor back inside to type your code.
* **Watch your editor's colors:** Most code editors highlight matching parentheses when you click next to one. If a parenthesis doesn't have a highlighted partner, one is missing!
* **Check the line above:** When Python reports a `SyntaxError` on a line that looks completely fine (like `greet("DebugLab")`), always check the line right above it for a missing `)`, `]`, `}`, or quotation mark.

## 6. Corrected Code (Manually Tested)
```python
def greet(name):
    print("Hello, " + name)

greet("DebugLab")
```

## 7. Manual Execution Verification (Docker `python:3.12-slim`)
- **Status:** `completed`
- **Exit Code:** `0`
```text
Hello, DebugLab
```
