# Sample 2: Runtime Error (ZeroDivisionError)
def calculate_average(numbers):
    total = sum(numbers)
    return total / len(numbers)


scores = []
print("Average:", calculate_average(scores))
