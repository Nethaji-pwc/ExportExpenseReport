"""CSV-based persistence for per-category budget limits."""

import csv
from pathlib import Path

from src.models.budget import BudgetConfig
from src.models.expense import Category


FIELDNAMES = ["category", "limit"]


class BudgetRepository:
    """Handles reading and writing budget configurations to a CSV file."""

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

    def load_all(self) -> dict[Category, BudgetConfig]:
        """Read all budget configs from the CSV file."""
        budgets: dict[Category, BudgetConfig] = {}
        with open(self._file_path, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                config = BudgetConfig.from_dict(row)
                budgets[config.category] = config
        return budgets

    def save_all(self, budgets: dict[Category, BudgetConfig]) -> None:
        """Overwrite the CSV file with all budget configurations."""
        with open(self._file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()
            for config in budgets.values():
                writer.writerow(config.to_dict())

    def set_budget(self, category: Category, config: BudgetConfig) -> None:
        """Set or update a single category's budget limit."""
        budgets = self.load_all()
        budgets[category] = config
        self.save_all(budgets)

    def remove_budget(self, category: Category) -> None:
        """Remove a category's budget limit."""
        budgets = self.load_all()
        budgets.pop(category, None)
        self.save_all(budgets)
