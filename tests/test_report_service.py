"""Tests for ReportService aggregations."""

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from src.data.expense_repository import ExpenseRepository
from src.models.expense import Category
from src.services.expense_service import ExpenseService
from src.services.report_service import ReportService


@pytest.fixture
def services(tmp_path: Path) -> tuple[ExpenseService, ReportService]:
    """ExpenseService and ReportService backed by a temp CSV."""
    repo = ExpenseRepository(tmp_path / "expenses.csv")
    expense_svc = ExpenseService(repo)
    report_svc = ReportService(expense_svc)
    return expense_svc, report_svc


class TestGrandTotal:
    """Tests for grand_total."""

    def test_empty(self, services: tuple[ExpenseService, ReportService]) -> None:
        _, report_svc = services
        assert report_svc.grand_total() == Decimal("0")

    def test_sum_all(self, services: tuple[ExpenseService, ReportService]) -> None:
        expense_svc, report_svc = services
        expense_svc.add_expense(
            Decimal("10.00"), Category.MEALS, "A", date(2026, 7, 1)
        )
        expense_svc.add_expense(
            Decimal("20.50"), Category.TRANSPORT, "B", date(2026, 7, 2)
        )
        assert report_svc.grand_total() == Decimal("30.50")


class TestTotalByCategory:
    """Tests for total_by_category."""

    def test_empty(self, services: tuple[ExpenseService, ReportService]) -> None:
        _, report_svc = services
        assert report_svc.total_by_category() == {}

    def test_groups_correctly(
        self, services: tuple[ExpenseService, ReportService]
    ) -> None:
        expense_svc, report_svc = services
        expense_svc.add_expense(
            Decimal("10.00"), Category.MEALS, "Lunch", date(2026, 7, 1)
        )
        expense_svc.add_expense(
            Decimal("20.00"), Category.MEALS, "Dinner", date(2026, 7, 1)
        )
        expense_svc.add_expense(
            Decimal("50.00"), Category.TRANSPORT, "Taxi", date(2026, 7, 1)
        )
        totals = report_svc.total_by_category()
        assert totals[Category.MEALS] == Decimal("30.00")
        assert totals[Category.TRANSPORT] == Decimal("50.00")


class TestMonthlyTotals:
    """Tests for monthly_totals."""

    def test_groups_by_month(
        self, services: tuple[ExpenseService, ReportService]
    ) -> None:
        expense_svc, report_svc = services
        expense_svc.add_expense(
            Decimal("100.00"), Category.OTHER, "Jul", date(2026, 7, 15)
        )
        expense_svc.add_expense(
            Decimal("200.00"), Category.OTHER, "Aug", date(2026, 8, 15)
        )
        expense_svc.add_expense(
            Decimal("50.00"), Category.OTHER, "Jul2", date(2026, 7, 20)
        )
        monthly = report_svc.monthly_totals()
        assert monthly["2026-07"] == Decimal("150.00")
        assert monthly["2026-08"] == Decimal("200.00")


class TestCategoryPercentage:
    """Tests for category_percentage."""

    def test_empty(self, services: tuple[ExpenseService, ReportService]) -> None:
        _, report_svc = services
        assert report_svc.category_percentage() == {}

    def test_percentages(
        self, services: tuple[ExpenseService, ReportService]
    ) -> None:
        expense_svc, report_svc = services
        expense_svc.add_expense(
            Decimal("75.00"), Category.MEALS, "A", date(2026, 7, 1)
        )
        expense_svc.add_expense(
            Decimal("25.00"), Category.TRANSPORT, "B", date(2026, 7, 1)
        )
        pcts = report_svc.category_percentage()
        assert pcts[Category.MEALS] == pytest.approx(75.0)
        assert pcts[Category.TRANSPORT] == pytest.approx(25.0)
