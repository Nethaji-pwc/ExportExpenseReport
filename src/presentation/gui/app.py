"""Normal desktop GUI — single window with form, table, and charts."""

import tkinter as tk
from datetime import date
from decimal import Decimal
from tkinter import messagebox, ttk

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from src.models.expense import Category, Expense
from src.presentation.formatters import format_currency
from src.presentation.validators import parse_amount, parse_date
from src.services.exceptions import ExpenseNotFoundError, ValidationError
from src.services.expense_service import ExpenseService
from src.services.report_service import ReportService


# Category colors for charts
CAT_COLORS = {
    Category.TRANSPORT: "#3B82F6",
    Category.ACCOMMODATION: "#8B5CF6",
    Category.MEALS: "#F59E0B",
    Category.ENTERTAINMENT: "#EC4899",
    Category.OFFICE_SUPPLIES: "#10B981",
    Category.COMMUNICATION: "#06B6D4",
    Category.OTHER: "#6B7280",
}


class App(ctk.CTk):
    """Desktop expense tracker — form, table, and charts in one window."""

    def __init__(
        self, expense_service: ExpenseService, report_service: ReportService
    ) -> None:
        super().__init__()
        self._expense_service = expense_service
        self._report_service = report_service
        self.title("Travel Expense Tracker")
        self.geometry("1150x700")
        self.minsize(1000, 600)
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        """Build the complete UI layout."""
        # Main container with two columns
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)

        self._build_form_section()
        self._build_table_section()
        self._build_charts_section()

    # ─── Add Expense Form ────────────────────────────────────────────────
    def _build_form_section(self) -> None:
        """Input form to add expenses."""
        form = ctk.CTkFrame(self, corner_radius=8)
        form.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))

        ctk.CTkLabel(form, text="Add Expense", font=("Segoe UI", 14, "bold")).grid(
            row=0, column=0, columnspan=6, padx=10, pady=(8, 5), sticky="w"
        )

        # Amount
        ctk.CTkLabel(form, text="Amount:").grid(row=1, column=0, padx=(10, 2), pady=8, sticky="w")
        self._amount = ctk.CTkEntry(form, placeholder_text="0.00", width=100)
        self._amount.grid(row=1, column=1, padx=2, pady=8)

        # Category
        ctk.CTkLabel(form, text="Category:").grid(row=1, column=2, padx=(10, 2), pady=8, sticky="w")
        self._category = ctk.CTkOptionMenu(
            form, values=[c.value for c in Category], width=150
        )
        self._category.grid(row=1, column=3, padx=2, pady=8)

        # Description
        ctk.CTkLabel(form, text="Description:").grid(row=2, column=0, padx=(10, 2), pady=8, sticky="w")
        self._description = ctk.CTkEntry(form, placeholder_text="Enter description", width=250)
        self._description.grid(row=2, column=1, columnspan=3, padx=2, pady=8, sticky="ew")

        # Date
        ctk.CTkLabel(form, text="Date:").grid(row=2, column=4, padx=(10, 2), pady=8, sticky="w")
        self._date = ctk.CTkEntry(form, placeholder_text="YYYY-MM-DD", width=120)
        self._date.grid(row=2, column=5, padx=(2, 10), pady=8)
        self._date.insert(0, date.today().isoformat())

        # Add button
        ctk.CTkButton(
            form, text="Add Expense", width=120, fg_color="#10B981",
            hover_color="#059669", command=self._add_expense
        ).grid(row=1, column=4, columnspan=2, padx=10, pady=8)

        form.grid_columnconfigure(1, weight=1)

    # ─── Expense Table ───────────────────────────────────────────────────
    def _build_table_section(self) -> None:
        """Scrollable expense table with delete button."""
        table_frame = ctk.CTkFrame(self, corner_radius=8)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        table_frame.grid_rowconfigure(1, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Header with title and delete button
        hdr = ctk.CTkFrame(table_frame, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=10, pady=(8, 2))
        hdr.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(hdr, text="Expenses", font=("Segoe UI", 13, "bold")).grid(
            row=0, column=0, sticky="w"
        )
        ctk.CTkButton(
            hdr, text="Delete Selected", width=120, fg_color="#EF4444",
            hover_color="#DC2626", command=self._delete_expense
        ).grid(row=0, column=1, sticky="e")

        # Treeview table
        tree_container = ctk.CTkFrame(table_frame, fg_color="transparent")
        tree_container.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)

        columns = ("id", "date", "category", "amount", "description")
        self._tree = ttk.Treeview(
            tree_container, columns=columns, show="headings", selectmode="browse"
        )
        self._tree.heading("id", text="ID")
        self._tree.heading("date", text="Date")
        self._tree.heading("category", text="Category")
        self._tree.heading("amount", text="Amount")
        self._tree.heading("description", text="Description")
        self._tree.column("id", width=40, minwidth=40)
        self._tree.column("date", width=90, minwidth=80)
        self._tree.column("category", width=130, minwidth=100)
        self._tree.column("amount", width=90, minwidth=70)
        self._tree.column("description", width=200, minwidth=150)

        scrollbar = ttk.Scrollbar(tree_container, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=scrollbar.set)
        self._tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

    # ─── Charts Panel ────────────────────────────────────────────────────
    def _build_charts_section(self) -> None:
        """Pie chart and bar chart on the right side."""
        charts = ctk.CTkFrame(self, corner_radius=8)
        charts.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(5, 10), pady=10)
        charts.grid_rowconfigure((0, 1), weight=1)
        charts.grid_columnconfigure(0, weight=1)

        # Summary label at top
        self._summary = ctk.CTkLabel(
            charts, text="", font=("Segoe UI", 12, "bold"), anchor="w"
        )
        self._summary.grid(row=0, column=0, sticky="new", padx=10, pady=(10, 0))

        # Pie chart
        pie_container = tk.Frame(charts)
        pie_container.grid(row=0, column=0, sticky="nsew", padx=5, pady=(30, 5))
        self._pie_fig = Figure(figsize=(4, 2.8), dpi=85)
        self._pie_ax = self._pie_fig.add_subplot(111)
        self._pie_canvas = FigureCanvasTkAgg(self._pie_fig, master=pie_container)
        self._pie_canvas.get_tk_widget().pack(fill="both", expand=True)

        # Bar chart
        bar_container = tk.Frame(charts)
        bar_container.grid(row=1, column=0, sticky="nsew", padx=5, pady=(5, 10))
        self._bar_fig = Figure(figsize=(4, 2.8), dpi=85)
        self._bar_ax = self._bar_fig.add_subplot(111)
        self._bar_canvas = FigureCanvasTkAgg(self._bar_fig, master=bar_container)
        self._bar_canvas.get_tk_widget().pack(fill="both", expand=True)

    # ─── Actions ─────────────────────────────────────────────────────────
    def _add_expense(self) -> None:
        """Validate form and add the expense."""
        try:
            amount = parse_amount(self._amount.get())
            category = Category(self._category.get())
            desc = self._description.get().strip()
            if not desc:
                messagebox.showwarning("Validation", "Description is required.")
                return
            exp_date = parse_date(self._date.get())
            self._expense_service.add_expense(amount, category, desc, exp_date)
            # Clear form
            self._amount.delete(0, "end")
            self._description.delete(0, "end")
            self._date.delete(0, "end")
            self._date.insert(0, date.today().isoformat())
            self._refresh()
        except (ValueError, ValidationError) as e:
            messagebox.showerror("Error", str(e))

    def _delete_expense(self) -> None:
        """Delete the selected expense from the table."""
        selected = self._tree.selection()
        if not selected:
            messagebox.showinfo("Info", "Select an expense to delete.")
            return
        item = self._tree.item(selected[0])
        expense_id = int(item["values"][0])
        confirm = messagebox.askyesno("Confirm", "Delete this expense?")
        if confirm:
            try:
                self._expense_service.delete_expense(expense_id)
                self._refresh()
            except ExpenseNotFoundError:
                self._refresh()

    # ─── Refresh All ─────────────────────────────────────────────────────
    def _refresh(self) -> None:
        """Reload table, charts, and summary."""
        self._refresh_table()
        self._refresh_summary()
        self._refresh_pie()
        self._refresh_bar()

    def _refresh_table(self) -> None:
        """Reload the expense table."""
        for item in self._tree.get_children():
            self._tree.delete(item)
        for exp in self._expense_service.get_all():
            self._tree.insert("", "end", values=(
                exp.id, exp.date.isoformat(), exp.category.value,
                format_currency(exp.amount), exp.description
            ))

    def _refresh_summary(self) -> None:
        """Update the summary text."""
        total = self._report_service.grand_total()
        count = len(self._expense_service.get_all())
        self._summary.configure(text=f"Total: {format_currency(total)}  |  Expenses: {count}")

    def _refresh_pie(self) -> None:
        """Draw the category pie chart."""
        self._pie_ax.clear()
        data = self._report_service.category_percentage()
        if data:
            labels = [c.value.replace("_", " ").title() for c in data.keys()]
            sizes = list(data.values())
            colors = [CAT_COLORS[c] for c in data.keys()]
            self._pie_ax.pie(
                sizes, labels=labels, colors=colors,
                autopct="%1.0f%%", startangle=90, textprops={"fontsize": 8}
            )
            self._pie_ax.set_title("Spending by Category", fontsize=10, fontweight="bold")
        else:
            self._pie_ax.text(0.5, 0.5, "No data", ha="center", fontsize=11)
        self._pie_fig.tight_layout()
        self._pie_canvas.draw()

    def _refresh_bar(self) -> None:
        """Draw the monthly bar chart."""
        self._bar_ax.clear()
        data = self._report_service.monthly_totals()
        if data:
            months = sorted(data.keys())
            amounts = [float(data[m]) for m in months]
            self._bar_ax.bar(months, amounts, color="#3B82F6", width=0.5)
            self._bar_ax.set_title("Monthly Spending", fontsize=10, fontweight="bold")
            self._bar_ax.set_ylabel("$", fontsize=9)
            self._bar_ax.spines[["top", "right"]].set_visible(False)
            self._bar_ax.tick_params(labelsize=8)
        else:
            self._bar_ax.text(0.5, 0.5, "No data", ha="center", fontsize=11)
        self._bar_fig.tight_layout()
        self._bar_canvas.draw()
