"""Aggregation and reporting logic for expenses."""

from decimal import Decimal

from src.models.expense import Category, Expense
from src.services.expense_service import ExpenseService


class ReportService:
    """Provides summary and aggregation reports over expenses."""

    def __init__(self, expense_service: ExpenseService) -> None:
        self._expense_service = expense_service

    def grand_total(self) -> Decimal:
        """Return the sum of all expense amounts."""
        expenses = self._expense_service.get_all()
        return sum((e.amount for e in expenses), Decimal("0"))

    def total_by_category(self) -> dict[Category, Decimal]:
        """Return total amount per category."""
        totals: dict[Category, Decimal] = {}
        for expense in self._expense_service.get_all():
            totals[expense.category] = (
                totals.get(expense.category, Decimal("0")) + expense.amount
            )
        return totals

    def monthly_totals(self) -> dict[str, Decimal]:
        """Return total amount per month (YYYY-MM format)."""
        totals: dict[str, Decimal] = {}
        for expense in self._expense_service.get_all():
            key = expense.date.strftime("%Y-%m")
            totals[key] = totals.get(key, Decimal("0")) + expense.amount
        return totals

    def category_percentage(self) -> dict[Category, float]:
        """Return each category's share as a percentage of grand total."""
        total = self.grand_total()
        if total == 0:
            return {}
        by_category = self.total_by_category()
        return {
            cat: float(amount / total * 100)
            for cat, amount in by_category.items()
        }
