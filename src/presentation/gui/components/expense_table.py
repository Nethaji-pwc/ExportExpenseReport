"""Scrollable expense table with row selection."""

from typing import Callable

import customtkinter as ctk

from src.models.expense import Expense
from src.presentation.formatters import format_currency
from src.presentation.gui import theme


COLUMNS = ("ID", "Date", "Category", "Amount", "Description")
COL_WIDTHS = (50, 100, 140, 100, 300)


class ExpenseTable(ctk.CTkScrollableFrame):
    """Displays expenses in a scrollable table with selectable rows."""

    def __init__(
        self, master: ctk.CTkFrame,
        on_select: Callable[[int], None] | None = None,
        on_double_click: Callable[[int], None] | None = None,
        **kwargs,
    ) -> None:
        super().__init__(master, **kwargs)
        self._on_select = on_select
        self._on_double_click = on_double_click
        self._selected_id: int | None = None
        self._row_frames: list[ctk.CTkFrame] = []
        self._build_header()

    def _build_header(self) -> None:
        """Create the table header row."""
        header = ctk.CTkFrame(self, fg_color="transparent", height=35)
        header.pack(fill="x", pady=(0, 5))
        for i, (col, width) in enumerate(zip(COLUMNS, COL_WIDTHS)):
            label = ctk.CTkLabel(
                header, text=col, font=theme.FONT_HEADING_SM,
                width=width, anchor="w",
            )
            label.grid(row=0, column=i, padx=(10, 5), sticky="w")

    def load_data(self, expenses: list[Expense]) -> None:
        """Clear and rebuild table rows from expense list."""
        for frame in self._row_frames:
            frame.destroy()
        self._row_frames.clear()
        self._selected_id = None
        if not expenses:
            self._show_empty_state()
            return
        for i, expense in enumerate(expenses):
            self._add_row(expense, i)

    def _show_empty_state(self) -> None:
        """Display a message when no expenses exist."""
        frame = ctk.CTkFrame(self, fg_color="transparent", height=60)
        frame.pack(fill="x", pady=20)
        ctk.CTkLabel(
            frame, text="No expenses found.",
            font=theme.FONT_BODY, text_color=theme.LIGHT["text_secondary"],
        ).pack()
        self._row_frames.append(frame)

    def _add_row(self, expense: Expense, index: int) -> None:
        """Add a single expense row to the table."""
        mode = ctk.get_appearance_mode().lower()
        palette = theme.get_palette(mode)
        bg = palette["row_alt"] if index % 2 == 0 else "transparent"
        row = ctk.CTkFrame(self, fg_color=bg, corner_radius=6, height=36)
        row.pack(fill="x", pady=1)
        row.grid_columnconfigure(4, weight=1)
        values = (
            str(expense.id),
            expense.date.isoformat(),
            expense.category.value,
            format_currency(expense.amount),
            expense.description,
        )
        for col_idx, (val, width) in enumerate(zip(values, COL_WIDTHS)):
            lbl = ctk.CTkLabel(
                row, text=val, font=theme.FONT_BODY,
                width=width, anchor="w",
            )
            lbl.grid(row=0, column=col_idx, padx=(10, 5), pady=6, sticky="w")
            lbl.bind("<Button-1>", lambda e, eid=expense.id: self._select(eid))
            lbl.bind("<Double-1>", lambda e, eid=expense.id: self._double_click(eid))
        row.bind("<Button-1>", lambda e, eid=expense.id: self._select(eid))
        row.bind("<Double-1>", lambda e, eid=expense.id: self._double_click(eid))
        self._row_frames.append(row)

    def _select(self, expense_id: int) -> None:
        """Handle row selection."""
        self._selected_id = expense_id
        if self._on_select:
            self._on_select(expense_id)

    def _double_click(self, expense_id: int) -> None:
        """Handle row double-click."""
        self._selected_id = expense_id
        if self._on_double_click:
            self._on_double_click(expense_id)

    def get_selected_id(self) -> int | None:
        """Return the currently selected expense ID."""
        return self._selected_id
