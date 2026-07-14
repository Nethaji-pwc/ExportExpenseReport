"""Tests for ExpenseService business logic."""

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from src.data.expense_repository import ExpenseRepository
from src.models.expense import Category
from src.services.exceptions import ExpenseNotFoundError, ValidationError
from src.services.expense_service import ExpenseService


@pytest.fixture
def service(tmp_path: Path) -> ExpenseService:
    """ExpenseService backed by a temporary CSV."""
    repo = ExpenseRepository(tmp_path / "expenses.csv")
    return ExpenseService(repo)


class TestAddExpense:
    """Tests for adding expenses."""

    def test_add_returns_expense(self, service: ExpenseService) -> None:
        expense = service.add_expense(
            Decimal("50.00"), Category.MEALS, "Dinner", date(2026, 7, 10)
        )
        assert expense.id == 1
        assert expense.amount == Decimal("50.00")
        assert expense.category == Category.MEALS

    def test_add_increments_id(self, service: ExpenseService) -> None:
        service.add_expense(
            Decimal("10.00"), Category.OTHER, "Item 1", date(2026, 7, 1)
        )
        second = service.add_expense(
            Decimal("20.00"), Category.OTHER, "Item 2", date(2026, 7, 2)
        )
        assert second.id == 2

    def test_add_zero_amount_raises(self, service: ExpenseService) -> None:
        with pytest.raises(ValidationError, match="positive"):
            service.add_expense(
                Decimal("0"), Category.MEALS, "Free", date(2026, 7, 1)
            )

    def test_add_negative_amount_raises(self, service: ExpenseService) -> None:
        with pytest.raises(ValidationError, match="positive"):
            service.add_expense(
                Decimal("-5.00"), Category.MEALS, "Negative", date(2026, 7, 1)
            )

    def test_add_empty_description_raises(self, service: ExpenseService) -> None:
        with pytest.raises(ValidationError, match="empty"):
            service.add_expense(
                Decimal("10.00"), Category.MEALS, "   ", date(2026, 7, 1)
            )


class TestGetExpenses:
    """Tests for retrieving expenses."""

    def test_get_all_empty(self, service: ExpenseService) -> None:
        assert service.get_all() == []

    def test_get_all_returns_added(self, service: ExpenseService) -> None:
        service.add_expense(
            Decimal("10.00"), Category.TRANSPORT, "Taxi", date(2026, 7, 1)
        )
        result = service.get_all()
        assert len(result) == 1
        assert result[0].description == "Taxi"

    def test_get_by_id_found(self, service: ExpenseService) -> None:
        service.add_expense(
            Decimal("10.00"), Category.TRANSPORT, "Taxi", date(2026, 7, 1)
        )
        expense = service.get_by_id(1)
        assert expense.description == "Taxi"

    def test_get_by_id_not_found(self, service: ExpenseService) -> None:
        with pytest.raises(ExpenseNotFoundError):
            service.get_by_id(999)


class TestUpdateExpense:
    """Tests for updating expenses."""

    def test_update_amount(self, service: ExpenseService) -> None:
        service.add_expense(
            Decimal("10.00"), Category.TRANSPORT, "Taxi", date(2026, 7, 1)
        )
        updated = service.update_expense(1, amount=Decimal("15.00"))
        assert updated.amount == Decimal("15.00")

    def test_update_category(self, service: ExpenseService) -> None:
        service.add_expense(
            Decimal("10.00"), Category.TRANSPORT, "Taxi", date(2026, 7, 1)
        )
        updated = service.update_expense(1, category=Category.OTHER)
        assert updated.category == Category.OTHER

    def test_update_persists(self, service: ExpenseService) -> None:
        service.add_expense(
            Decimal("10.00"), Category.TRANSPORT, "Taxi", date(2026, 7, 1)
        )
        service.update_expense(1, description="Updated taxi")
        reloaded = service.get_by_id(1)
        assert reloaded.description == "Updated taxi"

    def test_update_nonexistent_raises(self, service: ExpenseService) -> None:
        with pytest.raises(ExpenseNotFoundError):
            service.update_expense(999, amount=Decimal("5.00"))

    def test_update_invalid_amount_raises(self, service: ExpenseService) -> None:
        service.add_expense(
            Decimal("10.00"), Category.TRANSPORT, "Taxi", date(2026, 7, 1)
        )
        with pytest.raises(ValidationError):
            service.update_expense(1, amount=Decimal("-1.00"))


class TestDeleteExpense:
    """Tests for deleting expenses."""

    def test_delete_removes_expense(self, service: ExpenseService) -> None:
        service.add_expense(
            Decimal("10.00"), Category.TRANSPORT, "Taxi", date(2026, 7, 1)
        )
        service.delete_expense(1)
        assert service.get_all() == []

    def test_delete_nonexistent_raises(self, service: ExpenseService) -> None:
        with pytest.raises(ExpenseNotFoundError):
            service.delete_expense(999)


class TestFilters:
    """Tests for filtering expenses."""

    def test_filter_by_category(self, service: ExpenseService) -> None:
        service.add_expense(
            Decimal("10.00"), Category.TRANSPORT, "Taxi", date(2026, 7, 1)
        )
        service.add_expense(
            Decimal("20.00"), Category.MEALS, "Lunch", date(2026, 7, 1)
        )
        result = service.filter_by_category(Category.MEALS)
        assert len(result) == 1
        assert result[0].description == "Lunch"

    def test_filter_by_date_range(self, service: ExpenseService) -> None:
        service.add_expense(
            Decimal("10.00"), Category.TRANSPORT, "Day 1", date(2026, 7, 1)
        )
        service.add_expense(
            Decimal("20.00"), Category.TRANSPORT, "Day 5", date(2026, 7, 5)
        )
        service.add_expense(
            Decimal("30.00"), Category.TRANSPORT, "Day 10", date(2026, 7, 10)
        )
        result = service.filter_by_date_range(date(2026, 7, 3), date(2026, 7, 7))
        assert len(result) == 1
        assert result[0].description == "Day 5"

    def test_filter_by_date_range_inclusive(self, service: ExpenseService) -> None:
        service.add_expense(
            Decimal("10.00"), Category.OTHER, "Start", date(2026, 7, 1)
        )
        service.add_expense(
            Decimal("20.00"), Category.OTHER, "End", date(2026, 7, 5)
        )
        result = service.filter_by_date_range(date(2026, 7, 1), date(2026, 7, 5))
        assert len(result) == 2
