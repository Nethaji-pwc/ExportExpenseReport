"""Main application window — compact single-view layout."""

import tkinter as tk
from datetime import date
from decimal import Decimal

import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from src.models.expense import Category, Expense
from src.presentation.formatters import format_currency
from src.presentation.gui import theme
from src.presentation.validators import parse_amount, parse_date
from src.services.exceptions import ExpenseNotFoundError, ValidationError
from src.services.expense_service import ExpenseService
from src.services.report_service import ReportService


class App(ctk.CTk):
    """Compact single-window expense tracker with form, table, and charts."""

    def __init__(
        self, expense_service: ExpenseService, report_service: ReportService
    ) -> None:
        super().__init__()
        self._expense_service = expense_service
        self._report_service = report_service
        self._selected_id: int | None = None
        self._configure_window()
        self._build_ui()
        self._refresh_all()

    def _configure_window(self) -> None:
        self.title("✈ Travel Expense Tracker")
        self.geometry("1300x750")
        self.minsize(1100, 650)
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(1, weight=1)

    def _build_ui(self) -> None:
        self._build_top_bar()
        self._build_left_panel()
        self._build_right_panel()

    # ── Top Bar ──────────────────────────────────────────────────────────
    def _build_top_bar(self) -> None:
        bar = ctk.CTkFrame(self, height=50, corner_radius=0, fg_color=theme.SIDEBAR_BG)
        bar.grid(row=0, column=0, columnspan=2, sticky="ew")
        bar.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(
            bar, text="✈  Travel Expense Tracker",
            font=(theme.FONT_FAMILY, 16, "bold"), text_color=theme.SIDEBAR_TEXT,
        ).grid(row=0, column=0, padx=15, pady=10, sticky="w")
        # Stats
        self._stats_label = ctk.CTkLabel(
            bar, text="", font=theme.FONT_BODY, text_color=theme.SIDEBAR_TEXT,
        )
        self._stats_label.grid(row=0, column=1, padx=15, pady=10, sticky="e")
        # Theme toggle
        self._theme_var = ctk.StringVar(value="Dark")
        ctk.CTkSegmentedButton(
            bar, values=["Light", "Dark"], variable=self._theme_var,
            font=theme.FONT_SMALL, width=120,
            command=self._toggle_theme,
        ).grid(row=0, column=2, padx=15, pady=10)

    # ── Left Panel (Form + Table) ────────────────────────────────────────
    def _build_left_panel(self) -> None:
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.grid(row=1, column=0, sticky="nsew", padx=(10, 5), pady=8)
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(1, weight=1)
        self._build_add_form(left)
        self._build_table(left)

    def _build_add_form(self, parent: ctk.CTkFrame) -> None:
        form = ctk.CTkFrame(parent, corner_radius=10)
        form.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        form.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
        # Inputs
        self._amount_entry = ctk.CTkEntry(
            form, placeholder_text="Amount", font=theme.FONT_BODY,
            height=34, corner_radius=6, width=90,
        )
        self._amount_entry.grid(row=0, column=0, padx=(10, 4), pady=10, sticky="ew")
        self._category_var = ctk.StringVar(value=Category.MEALS.value)
        self._category_menu = ctk.CTkOptionMenu(
            form, values=[c.value for c in Category],
            variable=self._category_var, font=theme.FONT_SMALL,
            height=34, corner_radius=6, width=130,
        )
        self._category_menu.grid(row=0, column=1, padx=4, pady=10, sticky="ew")
        self._desc_entry = ctk.CTkEntry(
            form, placeholder_text="Description", font=theme.FONT_BODY,
            height=34, corner_radius=6,
        )
        self._desc_entry.grid(row=0, column=2, padx=4, pady=10, sticky="ew")
        self._date_entry = ctk.CTkEntry(
            form, placeholder_text="YYYY-MM-DD", font=theme.FONT_BODY,
            height=34, corner_radius=6, width=110,
        )
        self._date_entry.grid(row=0, column=3, padx=4, pady=10, sticky="ew")
        self._date_entry.insert(0, date.today().isoformat())
        # Add button
        ctk.CTkButton(
            form, text="+ Add", font=(theme.FONT_FAMILY, 13, "bold"),
            width=80, height=34, corner_radius=6,
            fg_color="#10B981", hover_color="#059669",
            command=self._add_expense,
        ).grid(row=0, column=4, padx=(4, 10), pady=10)
        # Error label
        self._error_label = ctk.CTkLabel(
            form, text="", font=theme.FONT_SMALL, text_color="#EF4444",
        )
        self._error_label.grid(row=1, column=0, columnspan=5, padx=10, pady=(0, 5), sticky="w")

    def _build_table(self, parent: ctk.CTkFrame) -> None:
        table_frame = ctk.CTkFrame(parent, corner_radius=10)
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(1, weight=1)
        # Table header with delete button
        hdr = ctk.CTkFrame(table_frame, fg_color="transparent", height=30)
        hdr.grid(row=0, column=0, sticky="ew", padx=10, pady=(8, 0))
        hdr.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            hdr, text="Expenses", font=theme.FONT_HEADING_SM,
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkButton(
            hdr, text="🗑 Delete", font=theme.FONT_SMALL,
            width=80, height=28, corner_radius=6,
            fg_color="#EF4444", hover_color="#DC2626",
            command=self._delete_selected,
        ).grid(row=0, column=1, sticky="e")
        # Scrollable table
        self._table = ctk.CTkScrollableFrame(table_frame, corner_radius=0)
        self._table.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self._table.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)

    # ── Right Panel (Charts) ─────────────────────────────────────────────
    def _build_right_panel(self) -> None:
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=1, column=1, sticky="nsew", padx=(5, 10), pady=8)
        right.grid_rowconfigure((0, 1), weight=1)
        right.grid_columnconfigure(0, weight=1)
        # Pie chart
        self._pie_frame = ctk.CTkFrame(right, corner_radius=10)
        self._pie_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 4))
        self._pie_fig = Figure(figsize=(4, 3), dpi=90)
        self._pie_ax = self._pie_fig.add_subplot(111)
        self._pie_inner = tk.Frame(self._pie_frame)
        self._pie_inner.pack(fill="both", expand=True, padx=5, pady=5)
        self._pie_canvas = FigureCanvasTkAgg(self._pie_fig, master=self._pie_inner)
        self._pie_canvas.get_tk_widget().pack(fill="both", expand=True)
        # Bar chart
        self._bar_frame = ctk.CTkFrame(right, corner_radius=10)
        self._bar_frame.grid(row=1, column=0, sticky="nsew", pady=(4, 0))
        self._bar_fig = Figure(figsize=(4, 3), dpi=90)
        self._bar_ax = self._bar_fig.add_subplot(111)
        self._bar_inner = tk.Frame(self._bar_frame)
        self._bar_inner.pack(fill="both", expand=True, padx=5, pady=5)
        self._bar_canvas = FigureCanvasTkAgg(self._bar_fig, master=self._bar_inner)
        self._bar_canvas.get_tk_widget().pack(fill="both", expand=True)

    # ── Actions ──────────────────────────────────────────────────────────
    def _add_expense(self) -> None:
        self._error_label.configure(text="")
        try:
            amount = parse_amount(self._amount_entry.get())
            category = Category(self._category_var.get())
            desc = self._desc_entry.get().strip()
            if not desc:
                self._error_label.configure(text="Description is required")
                return
            exp_date = parse_date(self._date_entry.get())
            self._expense_service.add_expense(amount, category, desc, exp_date)
            self._amount_entry.delete(0, "end")
            self._desc_entry.delete(0, "end")
            self._date_entry.delete(0, "end")
            self._date_entry.insert(0, date.today().isoformat())
            self._refresh_all()
        except (ValueError, ValidationError) as e:
            self._error_label.configure(text=str(e))

    def _delete_selected(self) -> None:
        if self._selected_id is None:
            return
        try:
            self._expense_service.delete_expense(self._selected_id)
            self._selected_id = None
            self._refresh_all()
        except ExpenseNotFoundError:
            self._refresh_all()

    def _select_row(self, expense_id: int) -> None:
        self._selected_id = expense_id
        self._highlight_selected()

    # ── Refresh ──────────────────────────────────────────────────────────
    def _refresh_all(self) -> None:
        self._refresh_stats()
        self._refresh_table()
        self._refresh_pie()
        self._refresh_bar()

    def _refresh_stats(self) -> None:
        total = self._report_service.grand_total()
        count = len(self._expense_service.get_all())
        avg = total / count if count > 0 else Decimal("0")
        self._stats_label.configure(
            text=f"Total: {format_currency(total)}  |  "
                 f"Count: {count}  |  Avg: {format_currency(avg)}"
        )

    def _refresh_table(self) -> None:
        for widget in self._table.winfo_children():
            widget.destroy()
        # Header row
        headers = ("ID", "Date", "Category", "Amount", "Description")
        for col, h in enumerate(headers):
            ctk.CTkLabel(
                self._table, text=h, font=theme.FONT_HEADING_SM,
            ).grid(row=0, column=col, padx=6, pady=(4, 6), sticky="w")
        # Data rows
        expenses = self._expense_service.get_all()
        mode = ctk.get_appearance_mode().lower()
        palette = theme.get_palette(mode)
        for i, exp in enumerate(expenses):
            bg = palette["row_alt"] if i % 2 == 0 else "transparent"
            row_frame = ctk.CTkFrame(self._table, fg_color=bg, corner_radius=4, height=28)
            row_frame.grid(row=i + 1, column=0, columnspan=5, sticky="ew", pady=1)
            row_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
            vals = (
                str(exp.id), exp.date.isoformat(), exp.category.value,
                format_currency(exp.amount), exp.description,
            )
            for col, val in enumerate(vals):
                lbl = ctk.CTkLabel(
                    row_frame, text=val, font=theme.FONT_BODY, anchor="w",
                )
                lbl.grid(row=0, column=col, padx=6, pady=3, sticky="w")
                lbl.bind("<Button-1>", lambda e, eid=exp.id: self._select_row(eid))
            row_frame.bind("<Button-1>", lambda e, eid=exp.id: self._select_row(eid))

    def _highlight_selected(self) -> None:
        """Visual feedback is handled by next refresh cycle."""
        pass

    def _refresh_pie(self) -> None:
        self._pie_ax.clear()
        data = self._report_service.category_percentage()
        mode = ctk.get_appearance_mode().lower()
        colors_cfg = theme.get_chart_colors(mode)
        self._pie_fig.set_facecolor(colors_cfg["figure.facecolor"])
        self._pie_ax.set_facecolor(colors_cfg["axes.facecolor"])
        if not data:
            self._pie_ax.text(0.5, 0.5, "No data", ha="center", fontsize=11,
                             color=colors_cfg["text.color"])
        else:
            labels = [c.value.replace("_", " ").title() for c in data.keys()]
            sizes = list(data.values())
            colors = [theme.CATEGORY_COLORS[c] for c in data.keys()]
            self._pie_ax.pie(
                sizes, labels=labels, colors=colors, autopct="%1.0f%%",
                startangle=90, textprops={"fontsize": 8, "color": colors_cfg["text.color"]},
            )
            self._pie_ax.set_title(
                "By Category", fontsize=11, fontweight="bold",
                color=colors_cfg["text.color"], pad=8,
            )
        self._pie_fig.tight_layout()
        self._pie_canvas.draw()
        self._pie_inner.configure(bg=colors_cfg["figure.facecolor"])

    def _refresh_bar(self) -> None:
        self._bar_ax.clear()
        data = self._report_service.monthly_totals()
        mode = ctk.get_appearance_mode().lower()
        colors_cfg = theme.get_chart_colors(mode)
        self._bar_fig.set_facecolor(colors_cfg["figure.facecolor"])
        self._bar_ax.set_facecolor(colors_cfg["axes.facecolor"])
        if not data:
            self._bar_ax.text(0.5, 0.5, "No data", ha="center", fontsize=11,
                             color=colors_cfg["text.color"])
        else:
            months = sorted(data.keys())
            amounts = [float(data[m]) for m in months]
            bars = self._bar_ax.bar(months, amounts, color="#3B82F6", width=0.5)
            for bar, amt in zip(bars, amounts):
                self._bar_ax.text(
                    bar.get_x() + bar.get_width() / 2, bar.get_height(),
                    f"${amt:,.0f}", ha="center", va="bottom",
                    fontsize=8, color=colors_cfg["text.color"],
                )
            self._bar_ax.set_title(
                "Monthly Spending", fontsize=11, fontweight="bold",
                color=colors_cfg["text.color"], pad=8,
            )
            self._bar_ax.spines[["top", "right"]].set_visible(False)
            self._bar_ax.tick_params(
                colors=colors_cfg["xtick.color"], labelsize=8,
            )
            self._bar_ax.set_ylabel("$", fontsize=9, color=colors_cfg["axes.labelcolor"])
        self._bar_fig.tight_layout()
        self._bar_canvas.draw()
        self._bar_inner.configure(bg=colors_cfg["figure.facecolor"])

    # ── Theme ────────────────────────────────────────────────────────────
    def _toggle_theme(self, value: str) -> None:
        ctk.set_appearance_mode(value.lower())
        self.after(100, self._refresh_all)
