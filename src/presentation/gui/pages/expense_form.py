"""Add/Edit expense modal dialog."""

from datetime import date
from typing import Callable

import customtkinter as ctk

from src.models.expense import Category, Expense
from src.presentation.gui import theme
from src.presentation.validators import parse_amount, parse_date
from src.services.exceptions import ValidationError
from src.services.expense_service import ExpenseService


class ExpenseForm(ctk.CTkToplevel):
    """Modal dialog for adding or editing an expense."""

    def __init__(
        self, master: ctk.CTk,
        expense_service: ExpenseService,
        on_save: Callable[[], None],
        expense: Expense | None = None,
    ) -> None:
        super().__init__(master)
        self._parent = master
        self._expense_service = expense_service
        self._on_save = on_save
        self._expense = expense
        self._is_edit = expense is not None
        self._configure_window()
        self._build_form()
        if self._is_edit:
            self._populate_fields()
        self.after(200, self._finalize_window)

    def _configure_window(self) -> None:
        """Set window title and size."""
        title = "Edit Expense" if self._is_edit else "Add Expense"
        self.title(title)
        self.geometry("420x520")
        self.resizable(False, False)
        self.grid_columnconfigure(0, weight=1)

    def _finalize_window(self) -> None:
        """Bring window to front and set focus on first field."""
        self.lift()
        self.attributes("-topmost", True)
        self.after(100, lambda: self.attributes("-topmost", False))
        self._amount_entry.focus_set()

    def _build_form(self) -> None:
        """Create form fields and buttons."""
        px = 30
        # Title
        ctk.CTkLabel(
            self, text="Edit Expense" if self._is_edit else "New Expense",
            font=theme.FONT_HEADING_MD,
        ).grid(row=0, column=0, pady=(25, 20), padx=px, sticky="ew")

        # Amount
        ctk.CTkLabel(
            self, text="Amount", font=theme.FONT_HEADING_SM, anchor="w",
        ).grid(row=1, column=0, sticky="w", padx=px)
        self._amount_entry = ctk.CTkEntry(
            self, placeholder_text="0.00", font=theme.FONT_BODY,
            height=38, corner_radius=8,
        )
        self._amount_entry.grid(row=2, column=0, sticky="ew", padx=px, pady=(4, 4))
        self._amount_error = ctk.CTkLabel(
            self, text="", font=theme.FONT_SMALL,
            text_color="#EF4444", anchor="w",
        )
        self._amount_error.grid(row=3, column=0, sticky="w", padx=px)

        # Category
        ctk.CTkLabel(
            self, text="Category", font=theme.FONT_HEADING_SM, anchor="w",
        ).grid(row=4, column=0, sticky="w", padx=px, pady=(8, 0))
        self._category_var = ctk.StringVar(value=Category.OTHER.value)
        self._category_menu = ctk.CTkOptionMenu(
            self, values=[c.value for c in Category],
            variable=self._category_var, font=theme.FONT_BODY,
            height=38, corner_radius=8,
        )
        self._category_menu.grid(row=5, column=0, sticky="ew", padx=px, pady=(4, 12))

        # Description
        ctk.CTkLabel(
            self, text="Description", font=theme.FONT_HEADING_SM, anchor="w",
        ).grid(row=6, column=0, sticky="w", padx=px)
        self._desc_entry = ctk.CTkEntry(
            self, placeholder_text="What was this for?", font=theme.FONT_BODY,
            height=38, corner_radius=8,
        )
        self._desc_entry.grid(row=7, column=0, sticky="ew", padx=px, pady=(4, 4))
        self._desc_error = ctk.CTkLabel(
            self, text="", font=theme.FONT_SMALL,
            text_color="#EF4444", anchor="w",
        )
        self._desc_error.grid(row=8, column=0, sticky="w", padx=px)

        # Date
        ctk.CTkLabel(
            self, text="Date", font=theme.FONT_HEADING_SM, anchor="w",
        ).grid(row=9, column=0, sticky="w", padx=px, pady=(8, 0))
        self._date_entry = ctk.CTkEntry(
            self, placeholder_text="YYYY-MM-DD", font=theme.FONT_BODY,
            height=38, corner_radius=8,
        )
        self._date_entry.grid(row=10, column=0, sticky="ew", padx=px, pady=(4, 4))
        if not self._is_edit:
            self._date_entry.insert(0, date.today().isoformat())
        self._date_error = ctk.CTkLabel(
            self, text="", font=theme.FONT_SMALL,
            text_color="#EF4444", anchor="w",
        )
        self._date_error.grid(row=11, column=0, sticky="w", padx=px)

        # Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=12, column=0, pady=(15, 25))
        ctk.CTkButton(
            btn_frame, text="Cancel", font=theme.FONT_BODY,
            width=120, fg_color="gray", hover_color="darkgray",
            command=self.destroy,
        ).pack(side="left", padx=10)
        ctk.CTkButton(
            btn_frame, text="Save", font=theme.FONT_BODY,
            width=120, fg_color=theme.LIGHT["primary"],
            hover_color=theme.LIGHT["primary_hover"],
            command=self._save,
        ).pack(side="left", padx=10)

    def _populate_fields(self) -> None:
        """Pre-fill form fields with existing expense data."""
        self._amount_entry.insert(0, str(self._expense.amount))
        self._category_var.set(self._expense.category.value)
        self._desc_entry.insert(0, self._expense.description)
        self._date_entry.insert(0, self._expense.date.isoformat())

    def _save(self) -> None:
        """Validate inputs and save the expense."""
        self._clear_errors()
        if not self._validate():
            return
        try:
            amount = parse_amount(self._amount_entry.get())
            category = Category(self._category_var.get())
            description = self._desc_entry.get().strip()
            expense_date = parse_date(self._date_entry.get())
            if self._is_edit:
                self._expense_service.update_expense(
                    self._expense.id, amount, category, description, expense_date
                )
            else:
                self._expense_service.add_expense(
                    amount, category, description, expense_date
                )
            self._on_save()
            self.destroy()
        except (ValueError, ValidationError) as e:
            self._amount_error.configure(text=str(e))

    def _validate(self) -> bool:
        """Validate all fields and show errors inline."""
        valid = True
        try:
            parse_amount(self._amount_entry.get())
        except ValueError as e:
            self._amount_error.configure(text=str(e))
            valid = False
        if not self._desc_entry.get().strip():
            self._desc_error.configure(text="Description is required")
            valid = False
        try:
            parse_date(self._date_entry.get())
        except ValueError as e:
            self._date_error.configure(text=str(e))
            valid = False
        return valid

    def _clear_errors(self) -> None:
        """Clear all error labels."""
        self._amount_error.configure(text="")
        self._desc_error.configure(text="")
        self._date_error.configure(text="")
