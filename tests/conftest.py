"""Shared test fixtures."""

from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import pytest

from src.models.expense import Category, Expense
from src.data.expense_repository import ExpenseRepository


@pytest.fixture
def sample_expense() -> Expense:
    """A single sample expense for testing."""
    return Expense(
        id=1,
        amount=Decimal("45.50"),
        category=Category.TRANSPORT,
        description="Uber to airport",
        date=date(2026, 7, 10),
        created_at=datetime(2026, 7, 10, 14, 30, 0),
    )


@pytest.fixture
def sample_expenses() -> list[Expense]:
    """Multiple sample expenses for testing."""
    return [
        Expense(
            id=1,
            amount=Decimal("45.50"),
            category=Category.TRANSPORT,
            description="Uber to airport",
            date=date(2026, 7, 10),
            created_at=datetime(2026, 7, 10, 14, 30, 0),
        ),
        Expense(
            id=2,
            amount=Decimal("120.00"),
            category=Category.ACCOMMODATION,
            description="Hotel one night",
            date=date(2026, 7, 10),
            created_at=datetime(2026, 7, 10, 15, 0, 0),
        ),
        Expense(
            id=3,
            amount=Decimal("25.75"),
            category=Category.MEALS,
            description="Lunch meeting",
            date=date(2026, 7, 11),
            created_at=datetime(2026, 7, 11, 12, 0, 0),
        ),
    ]


@pytest.fixture
def tmp_csv(tmp_path: Path) -> Path:
    """Path to a temporary CSV file for repository tests."""
    return tmp_path / "test_expenses.csv"


@pytest.fixture
def repository(tmp_csv: Path) -> ExpenseRepository:
    """An ExpenseRepository backed by a temporary CSV file."""
    return ExpenseRepository(tmp_csv)
