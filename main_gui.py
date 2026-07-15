"""GUI application entry point — wires layers and starts CustomTkinter."""

from pathlib import Path

import customtkinter as ctk

from src.data.budget_repository import BudgetRepository
from src.data.expense_repository import ExpenseRepository
from src.presentation.gui import App
from src.services.budget_service import BudgetService
from src.services.expense_service import ExpenseService
from src.services.report_service import ReportService


DATA_DIR = Path(__file__).parent / "data"
CSV_FILE = DATA_DIR / "expenses.csv"
BUDGET_FILE = DATA_DIR / "budgets.csv"


def main() -> None:
    """Initialize all layers and launch the GUI."""
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    repository = ExpenseRepository(CSV_FILE)
    expense_service = ExpenseService(repository)
    report_service = ReportService(expense_service)
    budget_repository = BudgetRepository(BUDGET_FILE)
    budget_service = BudgetService(budget_repository, report_service)

    app = App(expense_service, report_service, budget_service)
    app.mainloop()


if __name__ == "__main__":
    main()
