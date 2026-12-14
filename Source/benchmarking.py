from Source.decorators import timer

@timer
def calculate_total_expenses():
    expenses = [200, 500, 100, 300, 400, 250, 150, 600, 350, 450]
    return sum(expenses)


result = calculate_total_expenses()

print("Total Expenses:", result)