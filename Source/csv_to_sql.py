
import csv
from datetime import date
from pathlib import Path
from sqlalchemy import text

from Source.database import SessionLocal
from Source.db_models import TransactionDB

from datetime import date
from pathlib import Path
from jsonschema import validate, ValidationError
from Source.database import SessionLocal
from Source.db_models import TransactionDB
from Source.models import Category, Transaction
from Source.exceptions import TransactionError

TRANSACTION_SCHEMA = {
    "type": "object",
    "properties": {
        "amount": {"type": "number", "exclusiveMinimum": 0},
        "category": {"type": "string", "minLength": 1},
        "transaction_type": {"enum": ["Income", "Expense"]},
        "description": {"type": "string"},
        "date": {"type": "string"}
    },
    "required": ["amount", "category", "transaction_type"]
}

def migrate_csv_to_mysql(csv_file):

    session = SessionLocal()

    valid_count = 0
    inserted_count = 0
    invalid_count = 0

    try:
        with open(csv_file, mode="r", newline="", encoding="utf-8") as file:

            reader = csv.DictReader(file)
            print("CSV Headers:", reader.fieldnames)
            transactions = []

            for row_num, row in enumerate(reader, start=2):
                try:
                    row_data = {
                        "amount": float(row["amount"]),
                        "category": row["category"].strip(),
                        "transaction_type": row["transaction_type"].strip(),
                        "description": row.get("description", ""),
                        "date": row.get("date", "")
                    }
                    validate(instance=row_data, schema=TRANSACTION_SCHEMA)

                    parsed_date = date.fromisoformat(row_data["date"])
                    cat = Category(row_data["category"], row_data["transaction_type"])
                    tx = Transaction(
                        amount=row_data["amount"],
                        category=cat,
                        transaction_type=row_data["transaction_type"],
                        description=row_data["description"],
                        transaction_date=parsed_date
                    )

                    transaction = TransactionDB(
                        amount=tx.amount,
                        category=tx.category.name,
                        transaction_type=tx.transaction_type,
                        description=tx.description,
                        transaction_date=parsed_date
                    )
                    transactions.append(transaction)
                    valid_count += 1


                except (ValueError, KeyError, TypeError, ValidationError, TransactionError) as error:
                    invalid_count += 1
                    print(f"Skipping invalid row {row_num}: {row} | Error: {error}")


            session.execute(text(f"TRUNCATE TABLE {TransactionDB.__tablename__}"))
            session.add_all(transactions)
            session.commit()

            inserted_count = len(transactions)

            print("\nCSV Migration Completed!")
            print("Valid CSV records:", valid_count)
            print("Inserted MySQL records:", inserted_count)
            print("Invalid CSV records:", invalid_count)

    except Exception as error:
        session.rollback()
        print("Migration failed:", error)

    finally:
        session.close()


if __name__ == "__main__":

    csv_path = Path(__file__).parent / "test_transactions.csv"
    if csv_path.exists():
        migrate_csv_to_mysql(csv_path)
    else:
        print("CSV file not found:", csv_path)
