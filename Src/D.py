class Category:
    def __init__(self, name):
        self.name = name

class Transaction:
    def __init__(self, category, amount):
        self.category = category
        self.amount = amount

    def __str__(self):
        return f"{self.category.name}: ₹{self.amount}"

food = Category("Food")
transaction = Transaction(food, 250)

print(transaction)  # Output: Food: ₹250
