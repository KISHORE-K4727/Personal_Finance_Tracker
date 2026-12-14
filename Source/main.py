from datetime import date
from Source.models import Category, Transaction
from Source.transaction_manager import TransactionManager
from Source.exceptions import (
    TransactionError,
    InvalidAmountError,
    InvalidCategoryError,
    InvalidDateError,
)

food = Category.create_food_category()

try:
    
 with TransactionManager():
    t = Transaction(
        amount=250,
        category=food,
        transaction_type="Expense",
        description="Lunch",
        transaction_date=date.today()
    )
    print("Transaction saved:", t)

 """ Specific child errors go FIRST"""
except InvalidAmountError as e:
    print(f"Amount Error: {e}")

except InvalidCategoryError as e:
    print(f"Category Error: {e}")

except InvalidDateError as e:
    print(f"Date Error: {e}")

    """Base parent error goes LAST as a catch-all safety net"""
except TransactionError as e:
    print(f"Transaction Failed: {e}")

    """Suppress FileNotFoundError for backup file reading"""
from contextlib import suppress

with suppress(FileNotFoundError):
    with open("cleaned_sales_dat.csv", "r") as file:
        print(file.read())
        
from Source.transaction_context import transaction_context

with transaction_context():
    print("Adding transaction to Finance Tracker")

    



from Source.exceptions import TransactionError
from Source.logger_config import setup_logging


logger = setup_logging()
"""budget checking"""
def check_budget(total_expenses, budget_limit):

    if total_expenses >= budget_limit:
        logger.warning(
            "Budget limit reached or exceeded: Spent=%s, Budget=%s",
            total_expenses,
            budget_limit
        )

    elif total_expenses >= budget_limit * 0.8:
        logger.warning(
            "Budget approaching limit: Spent=%s, Budget=%s",
            total_expenses,
            budget_limit
        )

    else:
        logger.info(
            "Budget is healthy: Spent=%s, Budget=%s",
            total_expenses,
            budget_limit
        )

def create_transaction(amount, category, transaction_type, description):

    try:

        transaction = Transaction(
            amount,
            category,
            transaction_type,
            description,
            date.today()
        )

        logger.info(
            "Transaction created successfully: Amount=%s, Type=%s, Category=%s",
            amount,
            transaction_type,
            category.name
        )

        return transaction

    except TransactionError:

        logger.exception(
            "Failed to create transaction: Amount=%s",
            amount
        )

        return None


def main():

    logger.info("Finance Tracker started")

    category = Category(
        "Food",
        "Expense",
        "Food expenses"
    )

    transaction = create_transaction(
        500,
        category,
        "Expense",
        "Lunch"
    )

    if transaction:
        print("Transaction created:", transaction)

    logger.info("Finance Tracker execution completed")

check_budget(800, 10000)



from pathlib import Path
from Source.io_manager import import_csv, export_json

def main():
    base_dir = Path(__file__).parent
    csv_file = base_dir / "test_transactions.csv"
    json_file = base_dir / "transactions_export.json"

    # 1. Read from CSV into Python Transaction objects
    print("Importing transactions from CSV...\n")
    transactions = import_csv(csv_file)
    print(f"\nImported {len(transactions)} valid transactions.")

    # 2. Write Python Transaction objects out to JSON
    export_json(transactions, json_file)
    print(f"Exported valid transactions to {json_file.name}")

    # 3. Print a quick check of the first and last imported objects
    if transactions:
        print("\nFirst transaction:", transactions[0])
        print("Last transaction: ", transactions[-1])

if __name__ == "__main__":
    main()
