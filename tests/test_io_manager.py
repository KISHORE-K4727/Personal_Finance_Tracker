
import csv
import json
import pytest
from datetime import date

from Source.models import Category, Transaction
from Source.io_manager import import_csv, export_json


@pytest.fixture
def sample_transactions():
    category = Category("Food", "Expense")

    return [
        Transaction(
            500, category, "Expense",
            "Lunch", date(2026, 12, 14)
        ),
        Transaction(
            1000, category, "Expense",
            "Dinner", date(2026, 12, 14)
        )
    ]


# CSV IMPORT TESTS

def test_import_csv_valid_file(tmp_path):
    csv_file = tmp_path / "transactions.csv"

    csv_file.write_text(
        "amount,category,transaction_type,description,date\n"
        "500,Food,Expense,Lunch,2026-12-14\n",
        encoding="utf-8"
    )

    transactions = import_csv(csv_file)

    assert len(transactions) == 1
    assert transactions[0].amount == 500
    assert transactions[0].category.name == "Food"


def test_import_csv_multiple_records(tmp_path):
    csv_file = tmp_path / "transactions.csv"

    csv_file.write_text(
        "amount,category,transaction_type,description,date\n"
        "500,Food,Expense,Lunch,2026-12-14\n"
        "1000,Travel,Expense,Bus,2026-12-14\n",
        encoding="utf-8"
    )

    transactions = import_csv(csv_file)

    assert len(transactions) == 2


def test_import_csv_invalid_amount(tmp_path, capsys):
    csv_file = tmp_path / "transactions.csv"

    csv_file.write_text(
        "amount,category,transaction_type,description,date\n"
        "abc,Food,Expense,Lunch,2026-12-14\n",
        encoding="utf-8"
    )

    transactions = import_csv(csv_file)

    assert len(transactions) == 0
    assert "Skipping malformed row" in capsys.readouterr().out


def test_import_csv_invalid_type(tmp_path):
    csv_file = tmp_path / "transactions.csv"

    csv_file.write_text(
        "amount,category,transaction_type,description,date\n"
        "500,Food,Invalid,Lunch,2026-12-14\n",
        encoding="utf-8"
    )

    transactions = import_csv(csv_file)

    assert len(transactions) == 0


def test_import_csv_missing_file(tmp_path):
    csv_file = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        import_csv(csv_file)


# JSON EXPORT TESTS

def test_export_json_creates_file(tmp_path, sample_transactions):
    json_file = tmp_path / "transactions.json"

    export_json(sample_transactions, json_file)

    assert json_file.exists()


def test_export_json_content(tmp_path, sample_transactions):
    json_file = tmp_path / "transactions.json"

    export_json(sample_transactions, json_file)

    with json_file.open("r", encoding="utf-8") as file:
        data = json.load(file)

    assert len(data) == 2
    assert data[0]["amount"] == 500
    assert data[0]["category"] == "Food"
    assert data[0]["transaction_type"] == "Expense"


def test_export_json_empty_list(tmp_path):
    json_file = tmp_path / "empty.json"

    export_json([], json_file)

    with json_file.open("r", encoding="utf-8") as file:
        data = json.load(file)

    assert data == []


import Source.io_manager as io_manager
from datetime import datetime


def test_import_csv_with_monkeypatch(tmp_path, monkeypatch):

    file_path = tmp_path / "transactions.csv"

    file_path.write_text(
        "amount,category,transaction_type,description,date\n"
        "500,Food,Expense,Lunch,2026-12-08\n",
        encoding="utf-8"
    )

    class FakeDateTime:

        @staticmethod
        def now():
            return datetime(2026, 12, 14)

    monkeypatch.setattr(
        io_manager,
        "datetime",
        FakeDateTime
    )

    transactions = io_manager.import_csv(file_path)

    assert transactions[0].date == datetime(2026, 12, 14)