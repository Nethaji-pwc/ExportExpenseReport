"""Business logic for expense CRUD operations."""

from datetime import date, datetime
from decimal import Decimal

from src.data.expense_repository import ExpenseRepository
from src.models.expense import Category, Expense
from src.services.exceptions import ExpenseNotFoundError, ValidationError


class ExpenseService:
    """Provides validated CRUD operations and filtering for expenses."""

    def __init__(self, repository: ExpenseRepository) -> None:
        self._repository = repository

    def add_expense(
        self,
        amount: Decimal,
        category: Category,
        description: str,
        expense_date: date,
    ) -> Expense:
        """Create and persist a new expense after validation."""
        self._validate_amount(amount)
        self._validate_description(description)
        expense = Expense(
            id=self._repository.get_next_id(),
            amount=amount,
            category=category,
            description=description,
            date=expense_date,
            created_at=datetime.now(),
        )
        self._repository.append(expense)
        return expense

    def get_all(self) -> list[Expense]:
        """Return all expenses."""
        return self._repository.load_all()

    def get_by_id(self, expense_id: int) -> Expense:
        """Return a single expense by ID or raise ExpenseNotFoundError."""
        for expense in self._repository.load_all():
            if expense.id == expense_id:
                return expense
        raise ExpenseNotFoundError(expense_id)

    def update_expense(
        self,
        expense_id: int,
        amount: Decimal | None = None,
        category: Category | None = None,
        description: str | None = None,
        expense_date: date | None = None,
    ) -> Expense:
        """Update fields of an existing expense."""
        expenses = self._repository.load_all()
        expense = self._find_expense(expenses, expense_id)
        if amount is not None:
            self._validate_amount(amount)
            expense.amount = amount
        if category is not None:
            expense.category = category
        if description is not None:
            self._validate_description(description)
            expense.description = description
        if expense_date is not None:
            expense.date = expense_date
        self._repository.save_all(expenses)
        return expense

    def delete_expense(self, expense_id: int) -> None:
        """Delete an expense by ID."""
        expenses = self._repository.load_all()
        self._find_expense(expenses, expense_id)
        expenses = [e for e in expenses if e.id != expense_id]
        self._repository.save_all(expenses)

    def filter_by_category(self, category: Category) -> list[Expense]:
        """Return expenses matching the given category."""
        return [e for e in self._repository.load_all() if e.category == category]

    def filter_by_date_range(
        self, start: date, end: date
    ) -> list[Expense]:
        """Return expenses within the date range (inclusive)."""
        return [
            e for e in self._repository.load_all()
            if start <= e.date <= end
        ]

    def _validate_amount(self, amount: Decimal) -> None:
        if amount <= 0:
            raise ValidationError("Amount must be positive")

    def _validate_description(self, description: str) -> None:
        if not description.strip():
            raise ValidationError("Description cannot be empty")

    def _find_expense(
        self, expenses: list[Expense], expense_id: int
    ) -> Expense:
        for expense in expenses:
            if expense.id == expense_id:
                return expense
        raise ExpenseNotFoundError(expense_id)
