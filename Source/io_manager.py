import csv
import json
from pathlib import Path
from datetime import datetime
from jsonschema import validate, ValidationError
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

def import_csv(file_path):
    """Read transactions from a CSV file, validate each row, and return valid objects."""
    path = Path(file_path)
    valid_transactions = []

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row_num, row in enumerate(reader, start=2):
            try:
                """CSV reads everything as strings, so convert amount first"""
                row_data = {
                    "amount": float(row["amount"]),
                    "category": row["category"].strip(),
                    "transaction_type": row["transaction_type"].strip(),
                    "description": row.get("description", ""),
                    "date": row.get("date", "")
                }

                """2. Validate the row using jsonschema"""
                validate(instance=row_data, schema=TRANSACTION_SCHEMA)

                """3. Create your actual Python objects"""
                cat = Category(row_data["category"], row_data["transaction_type"])
                tx = Transaction(
                    amount=row_data["amount"],
                    category=cat,
                    transaction_type=row_data["transaction_type"],
                    description=row_data["description"],
                    transaction_date=datetime.now()
                )
                valid_transactions.append(tx)

            except (ValueError, KeyError, ValidationError, TransactionError) as e:
                """Skips malformed rows without crashing the whole import!"""
                print(f"Skipping malformed row {row_num}: {e}")

    return valid_transactions

def export_json(transactions, file_path):
    """Export a list of Transaction objects to a JSON file."""
    path = Path(file_path)
    data = [
        {
            "amount": tx.amount,
            "category": tx.category.name,
            "transaction_type": tx.transaction_type,
            "description": tx.description,
            "date": tx.date.isoformat()
        }
        for tx in transactions
    ]
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)
