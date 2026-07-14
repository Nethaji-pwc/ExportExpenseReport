"""Tests for the CLI presentation layer."""

from pathlib import Path
from unittest.mock import patch

import pytest

from src.data.expense_repository import ExpenseRepository
from src.presentation.cli import CLI
from src.presentation.formatters import format_currency, format_expense_table
from src.presentation.validators import parse_amount, parse_category, parse_date, parse_id
from src.services.expense_service import ExpenseService
from src.services.report_service import ReportService
from src.models.expense import Category
from decimal import Decimal
from datetime import date


@pytest.fixture
def cli(tmp_path: Path) -> CLI:
    """A CLI instance backed by a temporary CSV."""
    repo = ExpenseRepository(tmp_path / "expenses.csv")
    expense_svc = ExpenseService(repo)
    report_svc = ReportService(expense_svc)
    return CLI(expense_svc, report_svc)


class TestValidators:
    """Tests for input parsing validators."""

    def test_parse_amount_valid(self) -> None:
        assert parse_amount("45.50") == Decimal("45.50")

    def test_parse_amount_integer(self) -> None:
        assert parse_amount("100") == Decimal("100.00")

    def test_parse_amount_invalid(self) -> None:
        with pytest.raises(ValueError, match="Invalid amount"):
            parse_amount("abc")

    def test_parse_amount_zero(self) -> None:
        with pytest.raises(ValueError, match="greater than zero"):
            parse_amount("0")

    def test_parse_amount_negative(self) -> None:
        with pytest.raises(ValueError, match="greater than zero"):
            parse_amount("-5")

    def test_parse_date_valid(self) -> None:
        assert parse_date("2026-07-14") == date(2026, 7, 14)

    def test_parse_date_invalid(self) -> None:
        with pytest.raises(ValueError, match="Invalid date"):
            parse_date("14-07-2026")

    def test_parse_category_valid(self) -> None:
        assert parse_category("meals") == Category.MEALS

    def test_parse_category_case_insensitive(self) -> None:
        assert parse_category("TRANSPORT") == Category.TRANSPORT

    def test_parse_category_invalid(self) -> None:
        with pytest.raises(ValueError, match="Invalid category"):
            parse_category("FLYING")

    def test_parse_id_valid(self) -> None:
        assert parse_id("5") == 5

    def test_parse_id_invalid(self) -> None:
        with pytest.raises(ValueError, match="Invalid ID"):
            parse_id("abc")

    def test_parse_id_zero(self) -> None:
        with pytest.raises(ValueError, match="positive"):
            parse_id("0")


class TestFormatters:
    """Tests for output formatting."""

    def test_format_currency(self) -> None:
        assert format_currency(Decimal("1234.50")) == "$1,234.50"

    def test_format_expense_table_empty(self) -> None:
        assert format_expense_table([]) == "No expenses found."

    def test_format_expense_table_has_header(self, sample_expenses: list) -> None:
        result = format_expense_table(sample_expenses)
        assert "ID" in result
        assert "Date" in result
        assert "Category" in result


class TestCLIHandlers:
    """Tests for CLI menu handlers using monkeypatch."""

    def test_add_expense_flow(self, cli: CLI, capsys: pytest.CaptureFixture) -> None:
        inputs = iter(["50.00", "MEALS", "Test lunch", "2026-07-14"])
        with patch("builtins.input", lambda _: next(inputs)):
            cli._handle_add()
        output = capsys.readouterr().out
        assert "Expense added" in output
        assert "ID: 1" in output

    def test_add_expense_invalid_amount(
        self, cli: CLI, capsys: pytest.CaptureFixture
    ) -> None:
        inputs = iter(["abc", "MEALS", "Test", "2026-07-14"])
        with patch("builtins.input", lambda _: next(inputs)):
            cli._handle_add()
        output = capsys.readouterr().out
        assert "Error" in output

    def test_view_all_empty(self, cli: CLI, capsys: pytest.CaptureFixture) -> None:
        cli._handle_view_all()
        output = capsys.readouterr().out
        assert "No expenses found" in output

    def test_view_all_with_data(self, cli: CLI, capsys: pytest.CaptureFixture) -> None:
        inputs = iter(["25.00", "TRANSPORT", "Taxi", "2026-07-10"])
        with patch("builtins.input", lambda _: next(inputs)):
            cli._handle_add()
        capsys.readouterr()
        cli._handle_view_all()
        output = capsys.readouterr().out
        assert "Taxi" in output
        assert "TRANSPORT" in output

    def test_delete_confirmed(self, cli: CLI, capsys: pytest.CaptureFixture) -> None:
        add_inputs = iter(["25.00", "TRANSPORT", "Taxi", "2026-07-10"])
        with patch("builtins.input", lambda _: next(add_inputs)):
            cli._handle_add()
        capsys.readouterr()
        delete_inputs = iter(["1", "y"])
        with patch("builtins.input", lambda _: next(delete_inputs)):
            cli._handle_delete()
        output = capsys.readouterr().out
        assert "deleted" in output

    def test_delete_cancelled(self, cli: CLI, capsys: pytest.CaptureFixture) -> None:
        add_inputs = iter(["25.00", "TRANSPORT", "Taxi", "2026-07-10"])
        with patch("builtins.input", lambda _: next(add_inputs)):
            cli._handle_add()
        capsys.readouterr()
        delete_inputs = iter(["1", "n"])
        with patch("builtins.input", lambda _: next(delete_inputs)):
            cli._handle_delete()
        output = capsys.readouterr().out
        assert "Cancelled" in output

    def test_report_displays_totals(
        self, cli: CLI, capsys: pytest.CaptureFixture
    ) -> None:
        add_inputs = iter(["100.00", "MEALS", "Dinner", "2026-07-10"])
        with patch("builtins.input", lambda _: next(add_inputs)):
            cli._handle_add()
        capsys.readouterr()
        cli._handle_report()
        output = capsys.readouterr().out
        assert "Grand Total" in output
        assert "$100.00" in output

    def test_exit_raises_system_exit(self, cli: CLI) -> None:
        with pytest.raises(SystemExit):
            cli._handle_exit()

    def test_invalid_menu_option(
        self, cli: CLI, capsys: pytest.CaptureFixture
    ) -> None:
        cli._dispatch("99")
        output = capsys.readouterr().out
        assert "Invalid option" in output
