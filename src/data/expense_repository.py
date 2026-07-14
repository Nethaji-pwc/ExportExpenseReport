"""CSV-based persistence for expense records."""

import csv
from pathlib import Path

from src.models.expense import Expense


FIELDNAMES = ["id", "amount", "category", "description", "date", "created_at"]


class ExpenseRepository:
    """Handles reading and writing expenses to a CSV file."""

    def __init__(self, file_path: Path) -> None:
        self._file_path = file_path
        self._ensure_file_exists()

    def _ensure_file_exists(self) -> None:
        """Create the CSV file with headers if it does not exist."""
        if not self._file_path.exists():
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self._file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
                writer.writeheader()

    def load_all(self) -> list[Expense]:
        """Read all expense records from the CSV file."""
        expenses: list[Expense] = []
        with open(self._file_path, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                expenses.append(Expense.from_dict(row))
        return expenses

    def save_all(self, expenses: list[Expense]) -> None:
        """Overwrite the CSV file with the given list of expenses."""
        with open(self._file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()
            for expense in expenses:
                writer.writerow(expense.to_dict())

    def append(self, expense: Expense) -> None:
        """Append a single expense record to the CSV file."""
        with open(self._file_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writerow(expense.to_dict())

    def get_next_id(self) -> int:
        """Return the next available ID (max existing ID + 1)."""
        expenses = self.load_all()
        if not expenses:
            return 1
        return max(e.id for e in expenses) + 1
