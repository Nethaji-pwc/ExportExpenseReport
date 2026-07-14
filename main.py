"""Application entry point — wires layers and starts the CLI."""

from pathlib import Path

from src.data.expense_repository import ExpenseRepository
from src.presentation.cli import CLI
from src.services.expense_service import ExpenseService
from src.services.report_service import ReportService


DATA_DIR = Path(__file__).parent / "data"
CSV_FILE = DATA_DIR / "expenses.csv"


def main() -> None:
    """Initialize all layers and start the interactive CLI."""
    repository = ExpenseRepository(CSV_FILE)
    expense_service = ExpenseService(repository)
    report_service = ReportService(expense_service)
    cli = CLI(expense_service, report_service)
    cli.run()


if __name__ == "__main__":
    main()
