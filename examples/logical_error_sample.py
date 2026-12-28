# Sample 3: Logical Error (off-by-one / wrong formula for average)
def calculate_average(a, b):
    # Bug: missing parentheses around (a + b)
    return a + b / 2


print("Average of 10 and 20:", calculate_average(10, 20))
