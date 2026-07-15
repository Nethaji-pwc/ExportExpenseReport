"""Budget monitoring service — compares spending against limits."""

from dataclasses import dataclass
from decimal import Decimal

from src.data.budget_repository import BudgetRepository
from src.models.budget import ALERT_THRESHOLDS, AlertLevel, BudgetConfig
from src.models.expense import Category
from src.services.report_service import ReportService


@dataclass
class BudgetAlert:
    """A single budget alert for a category."""

    category: Category
    spent: Decimal
    limit: Decimal
    percentage: Decimal
    level: AlertLevel


class BudgetService:
    """Monitors spending against per-category budget limits."""

    def __init__(
        self,
        budget_repository: BudgetRepository,
        report_service: ReportService,
    ) -> None:
        self._repository = budget_repository
        self._report_service = report_service

    def get_all_budgets(self) -> dict[Category, BudgetConfig]:
        """Return all configured budget limits."""
        return self._repository.load_all()

    def set_budget(self, category: Category, limit: Decimal) -> None:
        """Set or update a category's budget limit."""
        config = BudgetConfig(category=category, limit=limit)
        self._repository.set_budget(category, config)

    def remove_budget(self, category: Category) -> None:
        """Remove a category's budget limit."""
        self._repository.remove_budget(category)

    def check_alerts(self) -> list[BudgetAlert]:
        """Check all categories and return alerts for those over threshold."""
        budgets = self._repository.load_all()
        if not budgets:
            return []
        totals = self._report_service.total_by_category()
        return self._evaluate_alerts(budgets, totals)

    def _evaluate_alerts(
        self,
        budgets: dict[Category, BudgetConfig],
        totals: dict[Category, Decimal],
    ) -> list[BudgetAlert]:
        """Compare spending to limits and generate alerts."""
        alerts: list[BudgetAlert] = []
        for category, config in budgets.items():
            spent = totals.get(category, Decimal("0"))
            level = self._determine_level(spent, config.limit)
            if level != AlertLevel.NONE:
                percentage = (spent / config.limit * 100) if config.limit > 0 else Decimal("0")
                alerts.append(BudgetAlert(
                    category=category,
                    spent=spent,
                    limit=config.limit,
                    percentage=percentage,
                    level=level,
                ))
        return sorted(alerts, key=lambda a: a.percentage, reverse=True)

    def _determine_level(self, spent: Decimal, limit: Decimal) -> AlertLevel:
        """Determine the alert level based on percentage of budget used."""
        if limit <= 0:
            return AlertLevel.NONE
        percentage = spent / limit * 100
        if percentage >= ALERT_THRESHOLDS[AlertLevel.EXCEEDED]:
            return AlertLevel.EXCEEDED
        if percentage >= ALERT_THRESHOLDS[AlertLevel.CRITICAL]:
            return AlertLevel.CRITICAL
        if percentage >= ALERT_THRESHOLDS[AlertLevel.WARNING]:
            return AlertLevel.WARNING
        return AlertLevel.NONE
