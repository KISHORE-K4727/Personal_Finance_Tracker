from datetime import date
from Source.models import Category, Transaction
from Source.exceptions import (
    TransactionError,
    InvalidAmountError,
    InvalidCategoryError,
    InvalidDateError,
)

food = Category.create_food_category()

try:
    # Attempt to create a transaction (change -250 to 250 to test success)
    t = Transaction(
        amount=-250,
        category=food,
        transaction_type="Expense",
        description="Lunch",
        transaction_date=date.today()
    )
    print("Transaction saved:", t)

# Specific child errors go FIRST
except InvalidAmountError as e:
    print(f"Amount Error: {e}")

except InvalidCategoryError as e:
    print(f"Category Error: {e}")

except InvalidDateError as e:
    print(f"Date Error: {e}")

# Base parent error goes LAST as a catch-all safety net
except TransactionError as e:
    print(f"Transaction Failed: {e}")
