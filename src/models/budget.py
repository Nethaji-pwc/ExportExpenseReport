"""Budget configuration model for per-category spending limits."""

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum

from src.models.expense import Category


class AlertLevel(Enum):
    """Budget alert severity levels."""

    NONE = "NONE"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"
    EXCEEDED = "EXCEEDED"


ALERT_THRESHOLDS: dict[AlertLevel, Decimal] = {
    AlertLevel.WARNING: Decimal("50"),
    AlertLevel.CRITICAL: Decimal("80"),
    AlertLevel.EXCEEDED: Decimal("100"),
}


@dataclass
class BudgetConfig:
    """Per-category budget limit configuration."""

    category: Category
    limit: Decimal

    def to_dict(self) -> dict[str, str]:
        """Serialize to dictionary for CSV storage."""
        return {
            "category": self.category.value,
            "limit": str(self.limit),
        }

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "BudgetConfig":
        """Reconstruct from a CSV row dictionary."""
        return cls(
            category=Category(data["category"]),
            limit=Decimal(data["limit"]),
        )
