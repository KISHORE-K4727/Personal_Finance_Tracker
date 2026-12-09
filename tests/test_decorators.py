from datetime import date
import pytest

from Source.models import Category, Transaction


def create_transaction(amount):

    category = Category(
        "Food",
        "Expense",
        "Food expenses"
    )

    return Transaction(
        amount,
        category,
        "Expense",
        "Lunch",
        date(2026, 12, 9)
    )

"""1: Test valid transaction amount"""
def test_valid_amount():

    transaction = create_transaction(200)

    assert transaction.amount == 200

"""2: Test invalid transaction amounts"""
def test_negative_amount():

    with pytest.raises(ValueError):
        create_transaction(-200)

"""3: Test invalid transaction amounts"""
def test_zero_amount():

    with pytest.raises(ValueError):
        create_transaction(0)

"""4: Test invalid transaction amounts"""
def test_string_amount():

    with pytest.raises(ValueError):
        create_transaction("hello")

"""5: Test invalid transaction amounts"""
def test_boolean_amount():

    with pytest.raises(ValueError):
        create_transaction(True)
