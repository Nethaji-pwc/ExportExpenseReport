"""Expenses list page with filtering and CRUD actions."""

import customtkinter as ctk

from src.models.expense import Category, Expense
from src.presentation.gui import theme
from src.presentation.gui.components.confirm_dialog import ConfirmDialog
from src.presentation.gui.components.expense_table import ExpenseTable
from src.presentation.gui.pages.expense_form import ExpenseForm
from src.presentation.validators import parse_date
from src.services.exceptions import ExpenseNotFoundError
from src.services.expense_service import ExpenseService


class ExpensesPage(ctk.CTkFrame):
    """Expense list with filters and CRUD actions."""

    def __init__(
        self, master: ctk.CTkFrame, expense_service: ExpenseService
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self._expense_service = expense_service
        self._selected_id: int | None = None
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._build_header()
        self._build_filter_bar()
        self._build_table()

    def _build_header(self) -> None:
        """Create title and action buttons."""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            header, text="Expenses", font=theme.FONT_HEADING_LG, anchor="w",
        ).grid(row=0, column=0, sticky="w")
        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.grid(row=0, column=1, sticky="e")
        ctk.CTkButton(
            btn_frame, text="+ Add New", font=theme.FONT_BODY,
            width=110, height=36, corner_radius=8,
            fg_color=theme.LIGHT["primary"],
            hover_color=theme.LIGHT["primary_hover"],
            command=self._open_add_form,
        ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(
            btn_frame, text="Edit", font=theme.FONT_BODY,
            width=80, height=36, corner_radius=8,
            fg_color="gray", hover_color="darkgray",
            command=self._open_edit_form,
        ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(
            btn_frame, text="Delete", font=theme.FONT_BODY,
            width=80, height=36, corner_radius=8,
            fg_color=theme.LIGHT["danger"],
            hover_color=theme.LIGHT["danger_hover"],
            command=self._confirm_delete,
        ).pack(side="left")

    def _build_filter_bar(self) -> None:
        """Create the filter controls row."""
        filters = ctk.CTkFrame(self, fg_color="transparent")
        filters.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        ctk.CTkLabel(filters, text="Category:", font=theme.FONT_BODY).pack(
            side="left", padx=(0, 5)
        )
        self._category_var = ctk.StringVar(value="All")
        categories = ["All"] + [c.value for c in Category]
        self._category_filter = ctk.CTkOptionMenu(
            filters, values=categories, variable=self._category_var,
            font=theme.FONT_BODY, width=160, height=32, corner_radius=8,
            command=lambda _: self._apply_filters(),
        )
        self._category_filter.pack(side="left", padx=(0, 15))
        ctk.CTkLabel(filters, text="From:", font=theme.FONT_BODY).pack(
            side="left", padx=(0, 5)
        )
        self._start_date = ctk.CTkEntry(
            filters, placeholder_text="YYYY-MM-DD", width=120, height=32,
            font=theme.FONT_BODY, corner_radius=8,
        )
        self._start_date.pack(side="left", padx=(0, 10))
        ctk.CTkLabel(filters, text="To:", font=theme.FONT_BODY).pack(
            side="left", padx=(0, 5)
        )
        self._end_date = ctk.CTkEntry(
            filters, placeholder_text="YYYY-MM-DD", width=120, height=32,
            font=theme.FONT_BODY, corner_radius=8,
        )
        self._end_date.pack(side="left", padx=(0, 15))
        ctk.CTkButton(
            filters, text="Apply", font=theme.FONT_BODY,
            width=70, height=32, corner_radius=8,
            command=self._apply_filters,
        ).pack(side="left", padx=(0, 5))
        ctk.CTkButton(
            filters, text="Clear", font=theme.FONT_BODY,
            width=70, height=32, corner_radius=8,
            fg_color="gray", hover_color="darkgray",
            command=self._clear_filters,
        ).pack(side="left")

    def _build_table(self) -> None:
        """Create the scrollable expense table."""
        self._table = ExpenseTable(
            self, on_select=self._on_row_select,
            on_double_click=self._on_row_double_click,
        )
        self._table.grid(row=2, column=0, sticky="nsew")

    def refresh(self) -> None:
        """Reload and display expenses."""
        self._apply_filters()

    def _apply_filters(self) -> None:
        """Load expenses with current filter settings."""
        category_val = self._category_var.get()
        start_raw = self._start_date.get().strip()
        end_raw = self._end_date.get().strip()
        expenses = self._get_filtered_expenses(category_val, start_raw, end_raw)
        self._table.load_data(expenses)

    def _get_filtered_expenses(
        self, category_val: str, start_raw: str, end_raw: str
    ) -> list[Expense]:
        """Apply category and date filters."""
        if category_val != "All":
            expenses = self._expense_service.filter_by_category(Category(category_val))
        else:
            expenses = self._expense_service.get_all()
        if start_raw and end_raw:
            try:
                start = parse_date(start_raw)
                end = parse_date(end_raw)
                expenses = [e for e in expenses if start <= e.date <= end]
            except ValueError:
                pass
        return expenses

    def _clear_filters(self) -> None:
        """Reset all filters and reload."""
        self._category_var.set("All")
        self._start_date.delete(0, "end")
        self._end_date.delete(0, "end")
        self._apply_filters()

    def _on_row_select(self, expense_id: int) -> None:
        """Store selected expense ID."""
        self._selected_id = expense_id

    def _on_row_double_click(self, expense_id: int) -> None:
        """Open edit form on double-click."""
        self._selected_id = expense_id
        self._open_edit_form()

    def _open_add_form(self) -> None:
        """Open the add expense dialog."""
        ExpenseForm(
            self.winfo_toplevel(), self._expense_service,
            on_save=self.refresh,
        )

    def _open_edit_form(self) -> None:
        """Open the edit expense dialog for the selected row."""
        if self._selected_id is None:
            return
        try:
            expense = self._expense_service.get_by_id(self._selected_id)
            ExpenseForm(
                self.winfo_toplevel(), self._expense_service,
                on_save=self.refresh, expense=expense,
            )
        except ExpenseNotFoundError:
            self.refresh()

    def _confirm_delete(self) -> None:
        """Show delete confirmation dialog."""
        if self._selected_id is None:
            return
        try:
            expense = self._expense_service.get_by_id(self._selected_id)
            ConfirmDialog(
                self.winfo_toplevel(),
                title="Delete Expense",
                message=f"Delete '{expense.description}' (${expense.amount})?",
                on_confirm=self._do_delete,
            )
        except ExpenseNotFoundError:
            self.refresh()

    def _do_delete(self) -> None:
        """Execute the delete and refresh."""
        if self._selected_id is not None:
            self._expense_service.delete_expense(self._selected_id)
            self._selected_id = None
            self.refresh()
