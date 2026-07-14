"""Expenses list page with inline add form and table."""

from datetime import date

import customtkinter as ctk

from src.models.expense import Category, Expense
from src.presentation.gui import theme
from src.presentation.gui.components.confirm_dialog import ConfirmDialog
from src.presentation.gui.components.expense_table import ExpenseTable
from src.presentation.validators import parse_amount, parse_date
from src.services.exceptions import ExpenseNotFoundError, ValidationError
from src.services.expense_service import ExpenseService


class ExpensesPage(ctk.CTkFrame):
    """Expense list with inline add form, filters, and delete."""

    def __init__(
        self, master: ctk.CTkFrame, expense_service: ExpenseService
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self._expense_service = expense_service
        self._selected_id: int | None = None
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        self._build_header()
        self._build_add_form()
        self._build_filter_bar()
        self._build_table()

    def _build_header(self) -> None:
        """Create title and delete button."""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            header, text="Expenses", font=theme.FONT_HEADING_LG, anchor="w",
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkButton(
            header, text="Delete Selected", font=theme.FONT_BODY,
            width=130, height=36, corner_radius=8,
            fg_color=theme.LIGHT["danger"],
            hover_color=theme.LIGHT["danger_hover"],
            command=self._confirm_delete,
        ).grid(row=0, column=1, sticky="e")

    def _build_add_form(self) -> None:
        """Create the inline add expense form."""
        form_frame = ctk.CTkFrame(self, corner_radius=12)
        form_frame.grid(row=1, column=0, sticky="ew", pady=(0, 15))
        form_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Row 1: Labels
        ctk.CTkLabel(
            form_frame, text="Amount", font=theme.FONT_HEADING_SM, anchor="w",
        ).grid(row=0, column=0, padx=(15, 5), pady=(12, 2), sticky="w")
        ctk.CTkLabel(
            form_frame, text="Category", font=theme.FONT_HEADING_SM, anchor="w",
        ).grid(row=0, column=1, padx=5, pady=(12, 2), sticky="w")
        ctk.CTkLabel(
            form_frame, text="Description", font=theme.FONT_HEADING_SM, anchor="w",
        ).grid(row=0, column=2, padx=5, pady=(12, 2), sticky="w")
        ctk.CTkLabel(
            form_frame, text="Date", font=theme.FONT_HEADING_SM, anchor="w",
        ).grid(row=0, column=3, padx=(5, 15), pady=(12, 2), sticky="w")

        # Row 2: Inputs
        self._amount_entry = ctk.CTkEntry(
            form_frame, placeholder_text="0.00", font=theme.FONT_BODY,
            height=36, corner_radius=8,
        )
        self._amount_entry.grid(row=1, column=0, padx=(15, 5), pady=(2, 5), sticky="ew")

        self._category_var = ctk.StringVar(value=Category.OTHER.value)
        self._category_menu = ctk.CTkOptionMenu(
            form_frame, values=[c.value for c in Category],
            variable=self._category_var, font=theme.FONT_BODY,
            height=36, corner_radius=8,
        )
        self._category_menu.grid(row=1, column=1, padx=5, pady=(2, 5), sticky="ew")

        self._desc_entry = ctk.CTkEntry(
            form_frame, placeholder_text="What was this for?",
            font=theme.FONT_BODY, height=36, corner_radius=8,
        )
        self._desc_entry.grid(row=1, column=2, padx=5, pady=(2, 5), sticky="ew")

        self._date_entry = ctk.CTkEntry(
            form_frame, placeholder_text="YYYY-MM-DD", font=theme.FONT_BODY,
            height=36, corner_radius=8,
        )
        self._date_entry.grid(row=1, column=3, padx=(5, 15), pady=(2, 5), sticky="ew")
        self._date_entry.insert(0, date.today().isoformat())

        # Row 3: Button + error message
        btn_row = ctk.CTkFrame(form_frame, fg_color="transparent")
        btn_row.grid(row=2, column=0, columnspan=4, padx=15, pady=(5, 12), sticky="ew")
        ctk.CTkButton(
            btn_row, text="Add Expense", font=theme.FONT_HEADING_SM,
            width=140, height=38, corner_radius=8,
            fg_color=theme.LIGHT["primary"],
            hover_color=theme.LIGHT["primary_hover"],
            command=self._add_expense,
        ).pack(side="left")
        self._error_label = ctk.CTkLabel(
            btn_row, text="", font=theme.FONT_SMALL,
            text_color="#EF4444", anchor="w",
        )
        self._error_label.pack(side="left", padx=(15, 0))

    def _build_filter_bar(self) -> None:
        """Create the filter controls row."""
        filters = ctk.CTkFrame(self, fg_color="transparent")
        filters.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        ctk.CTkLabel(filters, text="Filter:", font=theme.FONT_BODY).pack(
            side="left", padx=(0, 5)
        )
        self._filter_category_var = ctk.StringVar(value="All")
        categories = ["All"] + [c.value for c in Category]
        ctk.CTkOptionMenu(
            filters, values=categories, variable=self._filter_category_var,
            font=theme.FONT_BODY, width=150, height=32, corner_radius=8,
            command=lambda _: self._apply_filters(),
        ).pack(side="left", padx=(0, 15))
        ctk.CTkLabel(filters, text="From:", font=theme.FONT_BODY).pack(
            side="left", padx=(0, 5)
        )
        self._start_date = ctk.CTkEntry(
            filters, placeholder_text="YYYY-MM-DD", width=110, height=32,
            font=theme.FONT_BODY, corner_radius=8,
        )
        self._start_date.pack(side="left", padx=(0, 10))
        ctk.CTkLabel(filters, text="To:", font=theme.FONT_BODY).pack(
            side="left", padx=(0, 5)
        )
        self._end_date = ctk.CTkEntry(
            filters, placeholder_text="YYYY-MM-DD", width=110, height=32,
            font=theme.FONT_BODY, corner_radius=8,
        )
        self._end_date.pack(side="left", padx=(0, 10))
        ctk.CTkButton(
            filters, text="Apply", font=theme.FONT_BODY,
            width=60, height=32, corner_radius=8,
            command=self._apply_filters,
        ).pack(side="left", padx=(0, 5))
        ctk.CTkButton(
            filters, text="Clear", font=theme.FONT_BODY,
            width=60, height=32, corner_radius=8,
            fg_color="gray", hover_color="darkgray",
            command=self._clear_filters,
        ).pack(side="left")

    def _build_table(self) -> None:
        """Create the scrollable expense table."""
        self._table = ExpenseTable(
            self, on_select=self._on_row_select,
            on_double_click=self._on_row_select,
        )
        self._table.grid(row=3, column=0, sticky="nsew")

    def refresh(self) -> None:
        """Reload and display expenses."""
        self._apply_filters()

    def _add_expense(self) -> None:
        """Validate inputs and add the expense, then refresh the table."""
        self._error_label.configure(text="")
        try:
            amount = parse_amount(self._amount_entry.get())
            category = Category(self._category_var.get())
            description = self._desc_entry.get().strip()
            if not description:
                self._error_label.configure(text="Description is required")
                return
            expense_date = parse_date(self._date_entry.get())
            self._expense_service.add_expense(amount, category, description, expense_date)
            self._clear_form()
            self._apply_filters()
        except (ValueError, ValidationError) as e:
            self._error_label.configure(text=str(e))

    def _clear_form(self) -> None:
        """Clear the add form inputs after successful add."""
        self._amount_entry.delete(0, "end")
        self._category_var.set(Category.OTHER.value)
        self._desc_entry.delete(0, "end")
        self._date_entry.delete(0, "end")
        self._date_entry.insert(0, date.today().isoformat())
        self._error_label.configure(text="")

    def _apply_filters(self) -> None:
        """Load expenses with current filter settings."""
        category_val = self._filter_category_var.get()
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
        self._filter_category_var.set("All")
        self._start_date.delete(0, "end")
        self._end_date.delete(0, "end")
        self._apply_filters()

    def _on_row_select(self, expense_id: int) -> None:
        """Store selected expense ID."""
        self._selected_id = expense_id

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
