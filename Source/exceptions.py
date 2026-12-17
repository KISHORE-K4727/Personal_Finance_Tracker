class TransactionError(Exception):
    """Base exception for transaction-related errors."""


class InvalidAmountError(TransactionError,ValueError):
    """Raised when transaction amount is invalid."""


class InvalidCategoryError(TransactionError):
    """Raised when transaction category is invalid."""


class InvalidDateError(TransactionError):
    """Raised when transaction date is invalid."""


class TransactionNotFoundError(TransactionError):
    """Raised when a transaction cannot be found."""

class BudgetError(Exception):
    """Base exception for budget-related errors."""

class BudgetExceededError(BudgetError):
    """Raised when spending in a category exceeds its monthly budget limit."""
   