"""Tests for the Expense model and Category enum."""

from datetime import date, datetime
from decimal import Decimal

from src.models.expense import Category, Expense


class TestCategory:
    """Tests for the Category enum."""

    def test_all_categories_exist(self) -> None:
        expected = {
            "TRANSPORT", "ACCOMMODATION", "MEALS",
            "ENTERTAINMENT", "OFFICE_SUPPLIES", "COMMUNICATION", "OTHER",
        }
        actual = {c.value for c in Category}
        assert actual == expected

    def test_category_from_value(self) -> None:
        assert Category("TRANSPORT") == Category.TRANSPORT

    def test_invalid_category_raises(self) -> None:
        import pytest
        with pytest.raises(ValueError):
            Category("INVALID")


class TestExpense:
    """Tests for the Expense dataclass."""

    def test_creation(self, sample_expense: Expense) -> None:
        assert sample_expense.id == 1
        assert sample_expense.amount == Decimal("45.50")
        assert sample_expense.category == Category.TRANSPORT
        assert sample_expense.description == "Uber to airport"
        assert sample_expense.date == date(2026, 7, 10)

    def test_to_dict(self, sample_expense: Expense) -> None:
        result = sample_expense.to_dict()
        assert result == {
            "id": "1",
            "amount": "45.50",
            "category": "TRANSPORT",
            "description": "Uber to airport",
            "date": "2026-07-10",
            "created_at": "2026-07-10T14:30:00",
        }

    def test_from_dict(self) -> None:
        data = {
            "id": "2",
            "amount": "120.00",
            "category": "ACCOMMODATION",
            "description": "Hotel one night",
            "date": "2026-07-10",
            "created_at": "2026-07-10T15:00:00",
        }
        expense = Expense.from_dict(data)
        assert expense.id == 2
        assert expense.amount == Decimal("120.00")
        assert expense.category == Category.ACCOMMODATION
        assert expense.description == "Hotel one night"

    def test_round_trip(self, sample_expense: Expense) -> None:
        """to_dict -> from_dict should produce an identical expense."""
        reconstructed = Expense.from_dict(sample_expense.to_dict())
        assert reconstructed == sample_expense
