"""Add/Edit expense modal dialog."""

from datetime import date
from typing import Callable

import customtkinter as ctk

from src.models.expense import Category, Expense
from src.presentation.gui import theme
from src.presentation.gui.components.form_field import FormField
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
        self.after(100, self._finalize_window)

    def _configure_window(self) -> None:
        """Set window title and size."""
        title = "Edit Expense" if self._is_edit else "Add Expense"
        self.title(title)
        self.geometry("420x480")
        self.resizable(False, False)
        self.grid_columnconfigure(0, weight=1)

    def _finalize_window(self) -> None:
        """Center, make transient, and grab focus after window is rendered."""
        self.transient(self._parent)
        self.grab_set()
        self.lift()
        self.focus_force()
        self._center_on_parent(self._parent)

    def _build_form(self) -> None:
        """Create form fields and buttons."""
        pad = {"padx": 30, "sticky": "ew"}
        ctk.CTkLabel(
            self, text="Edit Expense" if self._is_edit else "New Expense",
            font=theme.FONT_HEADING_MD,
        ).grid(row=0, column=0, pady=(25, 20), **pad)
        self._amount_field = FormField(self, label="Amount", placeholder="0.00")
        self._amount_field.grid(row=1, column=0, pady=(0, 12), **pad)
        self._category_var = ctk.StringVar(value=Category.OTHER.value)
        ctk.CTkLabel(
            self, text="Category", font=theme.FONT_HEADING_SM, anchor="w",
        ).grid(row=2, column=0, sticky="w", padx=30)
        self._category_menu = ctk.CTkOptionMenu(
            self, values=[c.value for c in Category],
            variable=self._category_var, font=theme.FONT_BODY,
            height=38, corner_radius=8,
        )
        self._category_menu.grid(row=3, column=0, pady=(4, 12), **pad)
        self._desc_field = FormField(self, label="Description", placeholder="What was this for?")
        self._desc_field.grid(row=4, column=0, pady=(0, 12), **pad)
        self._date_field = FormField(
            self, label="Date", placeholder="YYYY-MM-DD"
        )
        self._date_field.grid(row=5, column=0, pady=(0, 20), **pad)
        if not self._is_edit:
            self._date_field.set_value(date.today().isoformat())
        self._build_buttons()

    def _build_buttons(self) -> None:
        """Create Save and Cancel buttons."""
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=6, column=0, pady=(0, 25))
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
        self._amount_field.set_value(str(self._expense.amount))
        self._category_var.set(self._expense.category.value)
        self._desc_field.set_value(self._expense.description)
        self._date_field.set_value(self._expense.date.isoformat())

    def _save(self) -> None:
        """Validate inputs and save the expense."""
        self._clear_errors()
        if not self._validate():
            return
        try:
            amount = parse_amount(self._amount_field.get_value())
            category = Category(self._category_var.get())
            description = self._desc_field.get_value().strip()
            expense_date = parse_date(self._date_field.get_value())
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
            self._amount_field.show_error(str(e))

    def _validate(self) -> bool:
        """Validate all fields and show errors."""
        valid = True
        try:
            parse_amount(self._amount_field.get_value())
        except ValueError as e:
            self._amount_field.show_error(str(e))
            valid = False
        if not self._desc_field.get_value().strip():
            self._desc_field.show_error("Description is required")
            valid = False
        try:
            parse_date(self._date_field.get_value())
        except ValueError as e:
            self._date_field.show_error(str(e))
            valid = False
        return valid

    def _clear_errors(self) -> None:
        """Clear all field error messages."""
        self._amount_field.clear_error()
        self._desc_field.clear_error()
        self._date_field.clear_error()

    def _center_on_parent(self, parent: ctk.CTk) -> None:
        """Center dialog over the parent window."""
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 420) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 480) // 2
        self.geometry(f"+{x}+{y}")
