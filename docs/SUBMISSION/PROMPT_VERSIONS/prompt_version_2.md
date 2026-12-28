# Prompt Version 2 — Step-by-Step Debugging Tutor

## Purpose
Walks the student through original code, concept, reasoning, correction, and prevention.

## Prompt Structure
```text
1. Understand the original code.
2. Identify the incorrect behavior.
3. Explain the underlying concept.
4. Walk through the reasoning.
5. Suggest a correction.
6. Explain how to prevent the mistake.
```

---

## Live Output — Syntax Error Sample

Here is a step-by-step walkthrough to help debug this error:

### 1. Understand the original code
Your code is trying to do two things:
1. Define a function named `greet` that accepts one parameter, `name`, and prints a greeting by joining `"Hello, "` with `name`.
2. Call `greet("DebugLab")` so that Python outputs `Hello, DebugLab`.

### 2. Identify the incorrect behavior
Instead of running and printing `Hello, DebugLab`, Python stops before executing any code and raises a `SyntaxError`:
* On newer Python versions (3.10+), you will see `SyntaxError: '(' was never closed` pointing to line 3 (`print("Hello, " + name`).
* On older Python versions, you will see `SyntaxError: invalid syntax` pointing to `greet("DebugLab")` on line 5.

In both cases, the root issue is the missing closing parenthesis `)` at the end of the `print` statement.

### 3. Explain the underlying concept
Before Python runs your program, it parses the text to check that it follows Python's grammar rules. One core rule is that **delimiters must be balanced**: every opening parenthesis `(` must have a matching closing parenthesis `)`.

Because Python allows expressions inside parentheses to span multiple lines, leaving a `(` unclosed causes Python to keep reading onto the following lines in search of the matching `)`. When it runs into the next statement (`greet("DebugLab")`), the grammar no longer makes sense inside `print(...)`, so Python halts with a `SyntaxError`.

### 4. Walk through the reasoning
Let's trace how Python reads the code line by line:
1. `def greet(name):` — Opening `(` and closing `)` match, followed by `:`. Valid syntax.
2. `    print("Hello, " + name` — Python sees `print(`, opening a function call. Inside, it sees `"Hello, "` (valid string) `+` (concatenation operator) `name` (variable). Then the line ends without a `)`.
3. *(Blank line)* — Python is still looking for the closing `)` for `print(`.
4. `greet("DebugLab")` — Python encounters the identifier `greet` right after `name` with no operator or closing `)` in between. Since `print("Hello, " + name greet(...))` is invalid syntax, parsing fails.

### 5. Suggest a correction
Add the missing closing parenthesis `)` at the end of the `print` line:

```python
def greet(name):
    print("Hello, " + name)

greet("DebugLab")
```

When you run this corrected code, it will print:
```text
Hello, DebugLab
```

### 6. Explain how to prevent the mistake
* **Use an editor with auto-closing brackets and linting:** Code editors like VS Code or PyCharm automatically insert `)` when you type `(`, highlight matching pairs, and underline unclosed parentheses in red before you even run the file.
* **Check the line above a `SyntaxError`:** If Python points a `SyntaxError` at the start of a normal-looking line (like `greet("DebugLab")`), always inspect the line immediately above it for unclosed `(`, `[`, `{`, or quotes.
* **Type delimiters as a pair first:** When writing function calls like `print()`, get in the habit of typing `print()` first and then moving your cursor inside to write the arguments.

---

## Live Output — Runtime Error Sample

Let’s walk through this bug step by step!

---

### 1. Understand the original code
Your `calculate_average` function is meant to find the arithmetic mean of a list of numbers:
1. `total = sum(numbers)` adds up all the values in `numbers`.
2. `len(numbers)` counts how many items are in `numbers`.
3. `return total / len(numbers)` divides the sum by the count and returns the result.
4. Outside the function, `scores` is initialized as an empty list `[]`, and you pass it to `calculate_average(scores)` inside `print(...)`.

---

### 2. Identify the incorrect behavior
When `scores` is an empty list (`[]`), the program crashes with a **`ZeroDivisionError: division by zero`** on the line:
```python
return total / len(numbers)
```
Instead of printing an average (or handling the missing data gracefully), the program terminates with a runtime error.

---

### 3. Explain the underlying concept
* **Division by zero:** In mathematics, dividing by zero is undefined. In Python, attempting to divide any number by `0` (using `/`, `//`, or `%`) raises a `ZeroDivisionError` at runtime.
* **Edge cases:** An *edge case* is an extreme or unusual input—like an empty list `[]`, a single-element list `[5]`, or `0`. Code that works fine for normal inputs like `[80, 90, 100]` often fails on edge cases unless you explicitly plan for them.

---

### 4. Walk through the reasoning
Let’s trace what Python does when `calculate_average([])` is called:
1. `numbers` is `[]`.
2. `total = sum([])` evaluates to `0` (Python’s `sum()` returns `0` for an empty list).
3. `len(numbers)` evaluates to `0` (there are 0 items in `[]`).
4. Python attempts `0 / 0`, which immediately raises `ZeroDivisionError`.

To fix this, we need to **check if the list is empty before dividing**. 

You also have a small design choice to make about what `calculate_average([])` *should* return:
* Return `0` (or `0.0`) if an empty list of scores should default to a 0 average.
* Return `None` if "no scores" means "no average exists."

Let's use a **guard clause** at the top of the function to handle the empty list safely before any division happens.

---

### 5. Suggest a correction
Here is the updated code using a guard clause that returns `0` when the list is empty:

```python
def calculate_average(numbers):
    if not numbers:  # Checks if the list is empty (same as len(numbers) == 0)
        return 0
    total = sum(numbers)
    return total / len(numbers)


scores = []
print("Average:", calculate_average(scores))  # Output: Average: 0
```

*(Note: If you want to distinguish between "an average of zero" and "no scores at all," you can return `None` instead of `0`—or `raise ValueError("Cannot calculate average of an empty list")` if empty input should be treated as invalid.)*

---

### 6. Explain how to prevent the mistake
* **Watch out for dynamic denominators:** Whenever you write `a / b` and `b` comes from a calculation (like `len(...)`, user input, or subtraction), pause and ask: *"Can `b` ever be `0`?"*
* **Use guard clauses early:** Put checks for invalid or empty inputs at the very top of your function so the rest of your function can assume the data is safe to work with.
* **Test edge cases explicitly:** After writing a function, always test it with:
  * Normal input: `calculate_average([10, 20, 30])`
  * Single item: `calculate_average([10])`
  * Empty input: `calculate_average([])`
  * Zeros: `calculate_average([0, 0])`

---

## Live Output — Logical Error Sample

Let's debug this step by step!

### 1. Understand the original code
The code defines a function `calculate_average(a, b)` intended to compute the average of two numbers, `a` and `b`. Inside the function, it evaluates the expression `a + b / 2` and returns the result. It then calls `calculate_average(10, 20)` and prints the returned value.

### 2. Identify the incorrect behavior
Python runs the code without raising any syntax or runtime errors, which tells us this is a **logical error**. Instead of returning the true average of `10` and `20` (which should be `15.0`), the function returns `20.0`.

### 3. Explain the underlying concept
This bug comes down to **operator precedence** (often remembered as PEMDAS/BODMAS in math). Just like in standard algebra, Python evaluates multiplication and division *before* addition and subtraction. Because `/` has higher precedence than `+`, Python performs the division first unless parentheses tell it to do otherwise.

### 4. Walk through the reasoning
Let's trace what Python actually does when `a = 10` and `b = 20`:

1. **Expression:** `10 + 20 / 2`
2. **Division happens first:** `20 / 2` evaluates to `10.0` (in Python 3, `/` always produces a float).
3. **Addition happens second:** `10 + 10.0` evaluates to `20.0`.

Notice how only `b` is being divided by `2`, while `a` is left untouched! To compute an average, we need the sum of both numbers *first*, and then divide that sum by `2`.

### 5. Suggest a correction
Wrap `a + b` in parentheses so that the addition is evaluated before the division:

```python
def calculate_average(a, b):
    return (a + b) / 2


print("Average of 10 and 20:", calculate_average(10, 20))
```

Now Python traces `(10 + 20) / 2` as `30 / 2`, which correctly prints `15.0`.

### 6. Explain how to prevent the mistake
* **Be explicit with parentheses:** Even when you think you know the order of operations, adding parentheses around grouped terms makes your intent clear to both Python and anyone reading your code.
* **Break calculations into steps:** For formulas with multiple operations, using an intermediate variable makes bugs much harder to hide:
  ```python
  total = a + b
  return total / 2
  ```
* **Test with simple, asymmetrical inputs:** If you had tested `calculate_average(10, 10)`, `10 + 10 / 2` would have returned `15.0` (still wrong, though closer) or `calculate_average(0, 0)` would have hidden the bug completely (`0.0`). Testing with distinct, easy-to-verify numbers like `(10, 20)` or `(0, 10)` quickly exposes precedence errors.
