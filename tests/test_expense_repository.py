"""Tests for the ExpenseRepository (CSV data layer)."""

from pathlib import Path

from src.data.expense_repository import ExpenseRepository
from src.models.expense import Expense


class TestExpenseRepository:
    """Tests for CSV read/write operations."""

    def test_creates_file_on_init(self, tmp_csv: Path) -> None:
        ExpenseRepository(tmp_csv)
        assert tmp_csv.exists()

    def test_created_file_has_headers(self, tmp_csv: Path) -> None:
        ExpenseRepository(tmp_csv)
        content = tmp_csv.read_text(encoding="utf-8")
        assert "id,amount,category,description,date,created_at" in content

    def test_load_all_empty(self, repository: ExpenseRepository) -> None:
        assert repository.load_all() == []

    def test_append_and_load(
        self, repository: ExpenseRepository, sample_expense: Expense
    ) -> None:
        repository.append(sample_expense)
        loaded = repository.load_all()
        assert len(loaded) == 1
        assert loaded[0] == sample_expense

    def test_append_multiple(
        self, repository: ExpenseRepository, sample_expenses: list[Expense]
    ) -> None:
        for expense in sample_expenses:
            repository.append(expense)
        loaded = repository.load_all()
        assert len(loaded) == 3
        assert loaded == sample_expenses

    def test_save_all_overwrites(
        self, repository: ExpenseRepository, sample_expenses: list[Expense]
    ) -> None:
        for expense in sample_expenses:
            repository.append(expense)
        repository.save_all(sample_expenses[:1])
        loaded = repository.load_all()
        assert len(loaded) == 1
        assert loaded[0] == sample_expenses[0]

    def test_get_next_id_empty(self, repository: ExpenseRepository) -> None:
        assert repository.get_next_id() == 1

    def test_get_next_id_with_data(
        self, repository: ExpenseRepository, sample_expenses: list[Expense]
    ) -> None:
        for expense in sample_expenses:
            repository.append(expense)
        assert repository.get_next_id() == 4

    def test_does_not_overwrite_existing_file(
        self, tmp_csv: Path, sample_expense: Expense
    ) -> None:
        repo1 = ExpenseRepository(tmp_csv)
        repo1.append(sample_expense)
        repo2 = ExpenseRepository(tmp_csv)
        assert len(repo2.load_all()) == 1
