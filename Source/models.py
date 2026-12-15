from Source.decorators import validate_amount
from datetime import date

from Source.exceptions import (
    TransactionError,
    InvalidAmountError,
    InvalidCategoryError,
    InvalidDateError,
    TransactionNotFoundError
)

class Category:
    """Represents an income or expense category."""

    __slots__ = ("name", "category_type", "description")

    def __init__(self, name, category_type, description=""):
        """Initialize a category with its name, type, and description."""

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Category name cannot be empty")

        if category_type not in ("Income", "Expense"):
            raise ValueError("Category type must be Income or Expense")

        if not isinstance(description, str):
            raise ValueError("Description must be a string")

        self.name = name.strip()
        self.category_type = category_type
        self.description = description

    @classmethod
    def create_food_category(cls):
        """Create and return a default food expense category."""
        return cls("Food", "Expense", "Food-related expenses")

    def __str__(self):
        """Return the category name and type as a string."""
        return f"{self.name} ({self.category_type})"


class Transaction:
    """Represents an income or expense transaction."""
   
    __slots__ = (
        "amount",
        "category",
        "transaction_type",
        "description",
        "date"
    )
    
    @validate_amount
    def __init__(self, amount, category, transaction_type,
                 description, transaction_date):
        """Initialize a transaction after validating its details."""

        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise InvalidAmountError("Amount must be a number")

        if amount <= 0:
            raise InvalidAmountError("Amount must be greater than zero")

        if not isinstance(category, Category):
            raise InvalidCategoryError("Category must be a Category object")

        if transaction_type not in ("Income", "Expense"):
            raise TransactionError("Invalid transaction type")

        if category.category_type != transaction_type:
            raise InvalidCategoryError("Transaction type must match category type")

        if not isinstance(description, str):
            raise TransactionError("Description must be a string")

        if not isinstance(transaction_date, date):
            raise InvalidDateError("Transaction date must be a date object")

        self.amount = amount
        self.category = category
        self.transaction_type = transaction_type
        self.description = description
        self.date = transaction_date

    def __str__(self):
        """Return a readable description of the transaction."""
        return (
            f"{self.transaction_type}: Rs.{self.amount} - {self.category.name}: {self.description} on {self.date}"
        )

    def __eq__(self, other):
        """Check whether two transactions contain equal data."""
        if not isinstance(other, Transaction):
            return NotImplemented

        return (
            self.amount == other.amount
            and self.category == other.category
            and self.transaction_type == other.transaction_type
            and self.description == other.description
            and self.date == other.date
        )

    def __lt__(self, other):
        """Compare two transactions based on their amounts."""
        if not isinstance(other, Transaction):
            return NotImplemented

        return self.amount < other.amount


class Budget:
    """Represents a spending budget for an expense category."""

    __slots__ = ("category", "limit_amount", "spent_amount")

    def __init__(self, category, limit_amount, spent_amount=0):
        """Initialize a budget with its category, limit, and spent amount."""

        if not isinstance(category, Category):
            raise ValueError("Invalid category")

        if category.category_type != "Expense":
            raise ValueError("Budget requires an expense category")

        if isinstance(limit_amount, bool) or not isinstance(limit_amount, (int, float)) or limit_amount <= 0:
            raise ValueError("Budget limit must be positive")

        if isinstance(spent_amount, bool) or not isinstance(spent_amount, (int, float)) or spent_amount < 0:
            raise ValueError("Spent amount cannot be negative")

        self.category = category
        self.limit_amount = limit_amount
        self.spent_amount = spent_amount

    @property
    def remaining(self):
        """Calculate and return the remaining budget amount."""
        return self.limit_amount - self.spent_amount

    def __str__(self):
        """Return the budget details as a readable string."""
        return (
            f"{self.category.name}: "
            f"Rs.{self.spent_amount}/Rs.{self.limit_amount}"
        )
    def is_over_budget(self):
        if self.spent_amount > self.limit_amount:
            return True
        return False
