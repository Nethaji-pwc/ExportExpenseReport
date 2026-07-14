"""Expense data model and category definitions."""

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum


class Category(Enum):
    """Predefined travel expense categories."""

    TRANSPORT = "TRANSPORT"
    ACCOMMODATION = "ACCOMMODATION"
    MEALS = "MEALS"
    ENTERTAINMENT = "ENTERTAINMENT"
    OFFICE_SUPPLIES = "OFFICE_SUPPLIES"
    COMMUNICATION = "COMMUNICATION"
    OTHER = "OTHER"


@dataclass
class Expense:
    """Represents a single expense record."""

    id: int
    amount: Decimal
    category: Category
    description: str
    date: date
    created_at: datetime

    def to_dict(self) -> dict[str, str]:
        """Serialize expense to a dictionary of strings for CSV writing."""
        return {
            "id": str(self.id),
            "amount": str(self.amount),
            "category": self.category.value,
            "description": self.description,
            "date": self.date.isoformat(),
            "created_at": self.created_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "Expense":
        """Deserialize an expense from a dictionary of strings (CSV row)."""
        return cls(
            id=int(data["id"]),
            amount=Decimal(data["amount"]),
            category=Category(data["category"]),
            description=data["description"],
            date=date.fromisoformat(data["date"]),
            created_at=datetime.fromisoformat(data["created_at"]),
        )
