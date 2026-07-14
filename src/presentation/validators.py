"""Input parsing and validation for CLI user input."""

from datetime import date
from decimal import Decimal, InvalidOperation

from src.models.expense import Category


def parse_amount(raw: str) -> Decimal:
    """Parse a string into a positive Decimal amount."""
    raw = raw.strip()
    try:
        amount = Decimal(raw)
    except InvalidOperation:
        raise ValueError(f"Invalid amount: '{raw}'. Enter a number (e.g. 45.50)")
    if amount <= 0:
        raise ValueError("Amount must be greater than zero")
    return amount.quantize(Decimal("0.01"))


def parse_date(raw: str) -> date:
    """Parse a date string in YYYY-MM-DD format."""
    raw = raw.strip()
    try:
        return date.fromisoformat(raw)
    except ValueError:
        raise ValueError(
            f"Invalid date: '{raw}'. Use YYYY-MM-DD format (e.g. 2026-07-14)"
        )


def parse_category(raw: str) -> Category:
    """Parse a string into a Category enum value (case-insensitive)."""
    raw = raw.strip().upper()
    try:
        return Category(raw)
    except ValueError:
        valid = ", ".join(c.value for c in Category)
        raise ValueError(f"Invalid category: '{raw}'. Choose from: {valid}")


def parse_id(raw: str) -> int:
    """Parse a string into a positive integer ID."""
    raw = raw.strip()
    try:
        value = int(raw)
    except ValueError:
        raise ValueError(f"Invalid ID: '{raw}'. Enter a whole number")
    if value <= 0:
        raise ValueError("ID must be a positive number")
    return value
