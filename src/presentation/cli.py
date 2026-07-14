"""Interactive CLI menu for the expense tracker."""

from src.presentation.formatters import (
    format_category_list,
    format_category_summary,
    format_currency,
    format_expense_table,
    format_monthly_summary,
)
from src.presentation.validators import parse_amount, parse_category, parse_date, parse_id
from src.services.exceptions import ExpenseNotFoundError, ValidationError
from src.services.expense_service import ExpenseService
from src.services.report_service import ReportService


MENU = """
========== EXPENSE TRACKER ==========
1. Add Expense
2. View All Expenses
3. Filter by Category
4. Filter by Date Range
5. Edit Expense
6. Delete Expense
7. Summary Report
8. Exit
=====================================
"""


class CLI:
    """Interactive command-line interface for the expense tracker."""

    def __init__(
        self, expense_service: ExpenseService, report_service: ReportService
    ) -> None:
        self._expense_service = expense_service
        self._report_service = report_service

    def run(self) -> None:
        """Start the main menu loop."""
        print("\nWelcome to the Travel Expense Tracker!")
        while True:
            print(MENU)
            choice = input("Select an option (1-8): ").strip()
            self._dispatch(choice)

    def _dispatch(self, choice: str) -> None:
        """Route menu choice to the appropriate handler."""
        handlers = {
            "1": self._handle_add,
            "2": self._handle_view_all,
            "3": self._handle_filter_category,
            "4": self._handle_filter_date,
            "5": self._handle_edit,
            "6": self._handle_delete,
            "7": self._handle_report,
            "8": self._handle_exit,
        }
        handler = handlers.get(choice)
        if handler:
            handler()
        else:
            print("Invalid option. Please select 1-8.")

    def _handle_add(self) -> None:
        """Collect input and add a new expense."""
        print(f"\nCategories: {format_category_list()}")
        try:
            amount = parse_amount(input("Amount: "))
            category = parse_category(input("Category: "))
            description = input("Description: ").strip()
            expense_date = parse_date(input("Date (YYYY-MM-DD): "))
            expense = self._expense_service.add_expense(
                amount, category, description, expense_date
            )
            print(f"\nExpense added (ID: {expense.id}, {format_currency(expense.amount)})")
        except (ValueError, ValidationError) as e:
            print(f"\nError: {e}")

    def _handle_view_all(self) -> None:
        """Display all expenses."""
        expenses = self._expense_service.get_all()
        print(f"\n{format_expense_table(expenses)}")

    def _handle_filter_category(self) -> None:
        """Filter and display expenses by category."""
        print(f"\nCategories: {format_category_list()}")
        try:
            category = parse_category(input("Category: "))
            expenses = self._expense_service.filter_by_category(category)
            print(f"\n{format_expense_table(expenses)}")
        except ValueError as e:
            print(f"\nError: {e}")

    def _handle_filter_date(self) -> None:
        """Filter and display expenses by date range."""
        try:
            start = parse_date(input("Start date (YYYY-MM-DD): "))
            end = parse_date(input("End date (YYYY-MM-DD): "))
            expenses = self._expense_service.filter_by_date_range(start, end)
            print(f"\n{format_expense_table(expenses)}")
        except ValueError as e:
            print(f"\nError: {e}")

    def _handle_edit(self) -> None:
        """Edit an existing expense."""
        try:
            expense_id = parse_id(input("Expense ID to edit: "))
            expense = self._expense_service.get_by_id(expense_id)
            print(f"\nEditing: {expense.description} ({format_currency(expense.amount)})")
            print("Press Enter to keep current value.\n")
            self._apply_edits(expense_id)
            print("Expense updated successfully.")
        except (ValueError, ExpenseNotFoundError, ValidationError) as e:
            print(f"\nError: {e}")

    def _apply_edits(self, expense_id: int) -> None:
        """Collect optional field edits and apply them."""
        raw_amount = input("New amount (or Enter to skip): ").strip()
        raw_category = input("New category (or Enter to skip): ").strip()
        raw_desc = input("New description (or Enter to skip): ").strip()
        raw_date = input("New date (or Enter to skip): ").strip()
        amount = parse_amount(raw_amount) if raw_amount else None
        category = parse_category(raw_category) if raw_category else None
        description = raw_desc if raw_desc else None
        expense_date = parse_date(raw_date) if raw_date else None
        self._expense_service.update_expense(
            expense_id, amount, category, description, expense_date
        )

    def _handle_delete(self) -> None:
        """Delete an expense by ID."""
        try:
            expense_id = parse_id(input("Expense ID to delete: "))
            expense = self._expense_service.get_by_id(expense_id)
            confirm = input(
                f"Delete '{expense.description}' ({format_currency(expense.amount)})? (y/n): "
            )
            if confirm.strip().lower() == "y":
                self._expense_service.delete_expense(expense_id)
                print("Expense deleted.")
            else:
                print("Cancelled.")
        except (ValueError, ExpenseNotFoundError) as e:
            print(f"\nError: {e}")

    def _handle_report(self) -> None:
        """Display summary reports."""
        grand = self._report_service.grand_total()
        print(f"\nGrand Total: {format_currency(grand)}")
        print(f"\n{format_category_summary(self._report_service.total_by_category())}")
        print(f"\n{format_monthly_summary(self._report_service.monthly_totals())}")

    def _handle_exit(self) -> None:
        """Exit the application."""
        print("\nGoodbye!")
        raise SystemExit(0)
