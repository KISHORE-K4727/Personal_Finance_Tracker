class Transaction:
    def __init__(self, amount, category, transaction_type, description, date):
        self.amount = amount
        self.category = category
        self.transaction_type = transaction_type
        self.description = description
        self.date = date

    def __eq__(self, other):
        if not isinstance(other, Transaction):
            return NotImplemented
        return (
            self.amount == other.amount
            and self.category == other.category
            and self.transaction_type == other.transaction_type
            and self.description == other.description
            and self.date == other.date
        )

t1 = Transaction(250, "Food", "Expense", "Lunch", "2026-12-08")
t2 = Transaction(250, "Food", "Expense", "Lunch", "2026-12-08")
t3 = Transaction(500, "Travel", "Expense", "Cab", "2026-12-08")

print(t1 == t2)        # True  (All 5 details match!)
print(t1 == t3)        # False (Different amount, category, description)
print(t1 != t3)        # True  (Python automatically flips __eq__ for !=)
print(t1 == "Lunch")   # False (Handled safely by NotImplemented)
