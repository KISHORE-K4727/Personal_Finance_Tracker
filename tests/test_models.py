from datetime import date
import pytest

from Source.models import Category, Transaction, Budget
@pytest.fixture
def sample_category():
    return Category("Food", "Expense")


@pytest.fixture
def sample_transaction(sample_category):
    return Transaction(
        500,
        sample_category,
        "Expense",
        "Lunch",
        date(2026, 12, 8)
    )


@pytest.fixture
def sample_budget(sample_category):
    return Budget(sample_category, 5000, 3000)

# TEST 1: Category creation
def test_category_creation():
    food = Category("Food", "Expense")

    assert food.name == "Food"
    assert food.category_type == "Expense"


# TEST 2: Transaction creation
def test_transaction_creation():
    food = Category("Food", "Expense")

    transaction = Transaction(
        500, food, "Expense", "Lunch", date(2026, 12, 8)
    )

    assert transaction.amount == 500
    assert transaction.category.name == "Food"


# TEST 3: Transaction equality
def test_transaction_equality():
    food = Category("Food", "Expense")

    t1 = Transaction(500, food, "Expense", "Lunch", date(2026, 12, 8))
    t2 = Transaction(500, food, "Expense", "Lunch", date(2026, 12, 8))

    assert t1 == t2


# TEST 4: Transaction comparison
def test_transaction_comparison():
    food = Category("Food", "Expense")

    t1 = Transaction(100, food, "Expense", "Tea", date(2026, 12, 8))
    t2 = Transaction(500, food, "Expense", "Lunch", date(2026, 12, 8))

    assert t1 < t2


# TEST 5: Budget remaining amount
def test_budget_remaining():
    food = Category("Food", "Expense")

    budget = Budget(food, 5000, 3000)

    assert budget.remaining == 2000


# TEST 6: Invalid transaction amount
def test_invalid_transaction_amount():
    food = Category("Food", "Expense")

    with pytest.raises(ValueError):
        Transaction(0, food, "Expense", "Lunch", date(2026, 12, 8))


# TEST 7: Invalid category
def test_invalid_category():
    with pytest.raises(ValueError):
        Category("", "Expense")


# TEST 8: Invalid budget
def test_invalid_budget():
    food = Category("Food", "Expense")

    with pytest.raises(ValueError):
        Budget(food, -5000)


# TEST 9: String representation
def test_transaction_string():
    food = Category("Food", "Expense")

    transaction = Transaction(
        500, food, "Expense", "Lunch", date(2026, 12, 8)
    )

    assert "500" in str(transaction)
## Test 10: Invalid category description
def test_invalid_category_description():
    with pytest.raises(ValueError):
        Category("Food", "Expense", 12345)


from Source.exceptions import InvalidAmountError

@pytest.mark.parametrize(
    "amount",
    [0, -100, -500]
)
def test_invalid_transaction_amounts(sample_category, amount):

    with pytest.raises(InvalidAmountError):
        Transaction(
            amount,
            sample_category,
            "Expense",
            "Test",
            date(2026, 12, 8)
        )