"""Domain-specific exceptions for the service layer."""


class ExpenseNotFoundError(Exception):
    """Raised when an expense with the given ID does not exist."""

    def __init__(self, expense_id: int) -> None:
        super().__init__(f"Expense with ID {expense_id} not found")
        self.expense_id = expense_id


class ValidationError(Exception):
    """Raised when input data fails business rule validation."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
