"""Desktop GUI with left-side tabs: Dashboard, Expenses, Summary, Budget."""

import tkinter as tk
from datetime import date
from decimal import Decimal
from tkinter import messagebox, ttk

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from src.models.budget import AlertLevel
from src.models.expense import Category
from src.presentation.formatters import format_currency
from src.presentation.validators import parse_amount, parse_date
from src.services.budget_service import BudgetService
from src.services.exceptions import ExpenseNotFoundError, ValidationError
from src.services.expense_service import ExpenseService
from src.services.report_service import ReportService


CAT_COLORS = {
    Category.TRANSPORT: "#3B82F6",
    Category.ACCOMMODATION: "#8B5CF6",
    Category.MEALS: "#F59E0B",
    Category.ENTERTAINMENT: "#EC4899",
    Category.OFFICE_SUPPLIES: "#10B981",
    Category.COMMUNICATION: "#06B6D4",
    Category.OTHER: "#6B7280",
}

ALERT_COLORS = {
    AlertLevel.WARNING: "#F59E0B",
    AlertLevel.CRITICAL: "#F97316",
    AlertLevel.EXCEEDED: "#EF4444",
}

ALERT_LABELS = {
    AlertLevel.WARNING: "Approaching budget",
    AlertLevel.CRITICAL: "Nearing limit",
    AlertLevel.EXCEEDED: "Budget exceeded",
}


class App(ctk.CTk):
    """Expense Tracker with left-side tab navigation."""

    def __init__(
        self,
        expense_service: ExpenseService,
        report_service: ReportService,
        budget_service: BudgetService | None = None,
    ) -> None:
        super().__init__()
        self._expense_service = expense_service
        self._report_service = report_service
        self._budget_service = budget_service
        self.title("Expense Tracker Report")
        self.geometry("1100x680")
        self.minsize(1000, 600)
        self._build_ui()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_sidebar()
        self._build_pages()
        self._navigate("Dashboard")

    # ─── Left Side Tabs (Sidebar) ────────────────────────────────────────
    def _build_sidebar(self) -> None:
        self._sidebar = ctk.CTkFrame(self, width=180, corner_radius=0, fg_color="#1B2838")
        self._sidebar.grid(row=0, column=0, sticky="ns")
        self._sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self._sidebar, text="Expense Tracker",
            font=("Segoe UI", 14, "bold"), text_color="#E8ECF0"
        ).pack(pady=(20, 30), padx=10)

        self._nav_buttons: dict[str, ctk.CTkButton] = {}
        tabs = [
            ("Dashboard", "📊"),
            ("Expenses", "💰"),
            ("Summary", "📈"),
            ("Budget", "🎯"),
        ]
        for name, icon in tabs:
            btn = ctk.CTkButton(
                self._sidebar, text=f" {icon}  {name}",
                font=("Segoe UI", 13), anchor="w",
                fg_color="transparent", text_color="#E8ECF0",
                hover_color="#2E4057", height=40,
                command=lambda n=name: self._navigate(n),
            )
            btn.pack(fill="x", padx=10, pady=3)
            self._nav_buttons[name] = btn

    # ─── Pages ───────────────────────────────────────────────────────────
    def _build_pages(self) -> None:
        self._content = ctk.CTkFrame(self, fg_color="transparent")
        self._content.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self._content.grid_columnconfigure(0, weight=1)
        self._content.grid_rowconfigure(0, weight=1)

        self._pages: dict[str, ctk.CTkFrame] = {}
        self._build_dashboard_page()
        self._build_expenses_page()
        self._build_summary_page()
        self._build_budget_page()

    def _navigate(self, name: str) -> None:
        for page in self._pages.values():
            page.grid_remove()
        self._pages[name].grid(row=0, column=0, sticky="nsew")
        for btn_name, btn in self._nav_buttons.items():
            btn.configure(fg_color="#2E4057" if btn_name == name else "transparent")
        if name == "Dashboard":
            self._refresh_dashboard()
        elif name == "Expenses":
            self._refresh_expenses()
        elif name == "Summary":
            self._refresh_summary()
        elif name == "Budget":
            self._refresh_budget()

    # ─── Dashboard Page ──────────────────────────────────────────────────
    def _build_dashboard_page(self) -> None:
        page = ctk.CTkFrame(self._content, fg_color="transparent")
        self._pages["Dashboard"] = page
        page.grid_columnconfigure(0, weight=3)
        page.grid_columnconfigure(1, weight=2)
        page.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            page, text="Dashboard", font=("Segoe UI", 20, "bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        # Stat cards
        cards = ctk.CTkFrame(page, fg_color="transparent")
        cards.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        cards.grid_columnconfigure((0, 1, 2), weight=1)
        self._card_total = self._make_card(cards, "Total Spent", "$0.00", 0)
        self._card_count = self._make_card(cards, "Expenses", "0", 1)
        self._card_avg = self._make_card(cards, "Average", "$0.00", 2)

        # Budget alerts banner
        self._alert_frame = ctk.CTkFrame(page, fg_color="transparent")
        self._alert_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 5))

        # Recent table (left)
        left = ctk.CTkFrame(page, fg_color="transparent")
        left.grid(row=3, column=0, sticky="nsew", padx=(0, 5))
        left.grid_rowconfigure(1, weight=1)
        left.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(left, text="Recent Expenses", font=("Segoe UI", 13, "bold")).grid(
            row=0, column=0, sticky="w", pady=(0, 5)
        )
        tree_f = ctk.CTkFrame(left, fg_color="transparent")
        tree_f.grid(row=1, column=0, sticky="nsew")
        tree_f.grid_rowconfigure(0, weight=1)
        tree_f.grid_columnconfigure(0, weight=1)
        cols = ("id", "date", "category", "amount", "description")
        self._dash_tree = ttk.Treeview(tree_f, columns=cols, show="headings", height=8)
        for c, w in zip(cols, (35, 80, 110, 80, 180)):
            self._dash_tree.heading(c, text=c.title())
            self._dash_tree.column(c, width=w)
        self._dash_tree.grid(row=0, column=0, sticky="nsew")

        # Pie chart (right)
        right = ctk.CTkFrame(page, corner_radius=8)
        right.grid(row=3, column=1, sticky="nsew", padx=(5, 0))
        pie_container = tk.Frame(right)
        pie_container.pack(fill="both", expand=True, padx=5, pady=5)
        self._dash_pie_fig = Figure(figsize=(3.5, 3), dpi=85)
        self._dash_pie_ax = self._dash_pie_fig.add_subplot(111)
        self._dash_pie_canvas = FigureCanvasTkAgg(self._dash_pie_fig, master=pie_container)
        self._dash_pie_canvas.get_tk_widget().pack(fill="both", expand=True)

    def _make_card(self, parent, label, value, col):
        card = ctk.CTkFrame(parent, corner_radius=8, height=75)
        card.grid(row=0, column=col, padx=5, sticky="ew")
        card.grid_propagate(False)
        ctk.CTkLabel(card, text=label, font=("Segoe UI", 11)).place(x=15, y=10)
        val_lbl = ctk.CTkLabel(card, text=value, font=("Segoe UI", 18, "bold"))
        val_lbl.place(x=15, y=35)
        return val_lbl

    # ─── Expenses Page ───────────────────────────────────────────────────
    def _build_expenses_page(self) -> None:
        page = ctk.CTkFrame(self._content, fg_color="transparent")
        self._pages["Expenses"] = page
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            page, text="Expenses", font=("Segoe UI", 20, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        # Add form
        form = ctk.CTkFrame(page, corner_radius=8)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        ctk.CTkLabel(form, text="Add Expense", font=("Segoe UI", 13, "bold")).grid(
            row=0, column=0, columnspan=6, padx=10, pady=(10, 5), sticky="w"
        )
        ctk.CTkLabel(form, text="Amount:").grid(row=1, column=0, padx=(10, 3), pady=8, sticky="w")
        self._exp_amount = ctk.CTkEntry(form, placeholder_text="0.00", width=90)
        self._exp_amount.grid(row=1, column=1, padx=3, pady=8)
        ctk.CTkLabel(form, text="Category:").grid(row=1, column=2, padx=(10, 3), pady=8, sticky="w")
        self._exp_category = ctk.CTkOptionMenu(form, values=[c.value for c in Category], width=140)
        self._exp_category.grid(row=1, column=3, padx=3, pady=8)
        ctk.CTkLabel(form, text="Date:").grid(row=1, column=4, padx=(10, 3), pady=8, sticky="w")
        self._exp_date = ctk.CTkEntry(form, placeholder_text="YYYY-MM-DD", width=110)
        self._exp_date.grid(row=1, column=5, padx=(3, 10), pady=8)
        self._exp_date.insert(0, date.today().isoformat())
        ctk.CTkLabel(form, text="Description:").grid(row=2, column=0, padx=(10, 3), pady=8, sticky="w")
        self._exp_desc = ctk.CTkEntry(form, placeholder_text="Description", width=280)
        self._exp_desc.grid(row=2, column=1, columnspan=3, padx=3, pady=8, sticky="ew")
        ctk.CTkButton(
            form, text="Add Expense", width=120, fg_color="#10B981",
            hover_color="#059669", command=self._add_expense
        ).grid(row=2, column=4, columnspan=2, padx=10, pady=8)

        # Filter bar
        filt = ctk.CTkFrame(page, fg_color="transparent")
        filt.grid(row=2, column=0, sticky="ew", pady=(0, 5))
        filt.grid_columnconfigure(5, weight=1)
        ctk.CTkLabel(filt, text="Filter by date:").grid(row=0, column=0, padx=(0, 5))
        ctk.CTkLabel(filt, text="From:").grid(row=0, column=1, padx=(5, 3))
        self._filter_from = ctk.CTkEntry(filt, placeholder_text="YYYY-MM-DD", width=110)
        self._filter_from.grid(row=0, column=2, padx=3)
        ctk.CTkLabel(filt, text="To:").grid(row=0, column=3, padx=(10, 3))
        self._filter_to = ctk.CTkEntry(filt, placeholder_text="YYYY-MM-DD", width=110)
        self._filter_to.grid(row=0, column=4, padx=3)
        ctk.CTkButton(
            filt, text="Filter", width=70, command=self._refresh_expenses
        ).grid(row=0, column=5, padx=(10, 3), sticky="w")
        ctk.CTkButton(
            filt, text="Clear", width=70, fg_color="gray",
            hover_color="darkgray", command=self._clear_filter
        ).grid(row=0, column=6, padx=3, sticky="w")
        ctk.CTkButton(
            filt, text="Delete Selected", width=120, fg_color="#EF4444",
            hover_color="#DC2626", command=self._delete_expense
        ).grid(row=0, column=7, padx=(10, 0), sticky="e")

        # Table
        tree_f = ctk.CTkFrame(page, fg_color="transparent")
        tree_f.grid(row=3, column=0, sticky="nsew")
        tree_f.grid_rowconfigure(0, weight=1)
        tree_f.grid_columnconfigure(0, weight=1)
        cols = ("id", "date", "category", "amount", "description")
        self._exp_tree = ttk.Treeview(tree_f, columns=cols, show="headings", selectmode="browse")
        for c, w in zip(cols, (40, 90, 130, 90, 280)):
            self._exp_tree.heading(c, text=c.title())
            self._exp_tree.column(c, width=w)
        scroll = ttk.Scrollbar(tree_f, orient="vertical", command=self._exp_tree.yview)
        self._exp_tree.configure(yscrollcommand=scroll.set)
        self._exp_tree.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")

    # ─── Summary Page ────────────────────────────────────────────────────
    def _build_summary_page(self) -> None:
        page = ctk.CTkFrame(self._content, fg_color="transparent")
        self._pages["Summary"] = page
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            page, text="Summary", font=("Segoe UI", 20, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        # Chart type selector
        sel_frame = ctk.CTkFrame(page, fg_color="transparent")
        sel_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        ctk.CTkLabel(sel_frame, text="Chart Type:").pack(side="left", padx=(0, 10))
        self._chart_type = ctk.CTkSegmentedButton(
            sel_frame, values=["Pie Chart", "Bar Chart", "Line Chart"],
            command=self._on_chart_type_change
        )
        self._chart_type.set("Pie Chart")
        self._chart_type.pack(side="left")
        self._summary_info = ctk.CTkLabel(sel_frame, text="", font=("Segoe UI", 11))
        self._summary_info.pack(side="right", padx=10)

        # Chart area
        chart_frame = ctk.CTkFrame(page, corner_radius=8)
        chart_frame.grid(row=2, column=0, sticky="nsew")
        chart_container = tk.Frame(chart_frame)
        chart_container.pack(fill="both", expand=True, padx=10, pady=10)
        self._sum_fig = Figure(figsize=(8, 4.5), dpi=90)
        self._sum_ax = self._sum_fig.add_subplot(111)
        self._sum_canvas = FigureCanvasTkAgg(self._sum_fig, master=chart_container)
        self._sum_canvas.get_tk_widget().pack(fill="both", expand=True)

    def _on_chart_type_change(self, value: str) -> None:
        self._refresh_summary()

    # ─── Actions ─────────────────────────────────────────────────────────
    def _add_expense(self) -> None:
        try:
            amount = parse_amount(self._exp_amount.get())
            category = Category(self._exp_category.get())
            desc = self._exp_desc.get().strip()
            if not desc:
                messagebox.showwarning("Validation", "Description is required.")
                return
            exp_date = parse_date(self._exp_date.get())
            self._expense_service.add_expense(amount, category, desc, exp_date)
            self._exp_amount.delete(0, "end")
            self._exp_desc.delete(0, "end")
            self._exp_date.delete(0, "end")
            self._exp_date.insert(0, date.today().isoformat())
            self._refresh_expenses()
            messagebox.showinfo("Success", "Expense added!")
        except (ValueError, ValidationError) as e:
            messagebox.showerror("Error", str(e))

    def _delete_expense(self) -> None:
        selected = self._exp_tree.selection()
        if not selected:
            messagebox.showinfo("Info", "Select an expense to delete.")
            return
        item = self._exp_tree.item(selected[0])
        expense_id = int(item["values"][0])
        if messagebox.askyesno("Confirm", "Delete this expense?"):
            try:
                self._expense_service.delete_expense(expense_id)
                self._refresh_expenses()
            except ExpenseNotFoundError:
                self._refresh_expenses()

    def _clear_filter(self) -> None:
        self._filter_from.delete(0, "end")
        self._filter_to.delete(0, "end")
        self._refresh_expenses()

    # ─── Refresh ─────────────────────────────────────────────────────────
    def _refresh_dashboard(self) -> None:
        total = self._report_service.grand_total()
        expenses = self._expense_service.get_all()
        count = len(expenses)
        avg = total / count if count > 0 else Decimal("0")
        self._card_total.configure(text=format_currency(total))
        self._card_count.configure(text=str(count))
        self._card_avg.configure(text=format_currency(avg))
        self._refresh_alerts()
        for item in self._dash_tree.get_children():
            self._dash_tree.delete(item)
        for exp in expenses[-5:]:
            self._dash_tree.insert("", "end", values=(
                exp.id, exp.date.isoformat(), exp.category.value,
                format_currency(exp.amount), exp.description
            ))
        # Pie chart
        self._dash_pie_ax.clear()
        data = self._report_service.category_percentage()
        if data:
            labels = [c.value.replace("_", " ").title() for c in data.keys()]
            sizes = list(data.values())
            colors = [CAT_COLORS[c] for c in data.keys()]
            self._dash_pie_ax.pie(
                sizes, labels=labels, colors=colors,
                autopct="%1.0f%%", startangle=90, textprops={"fontsize": 8}
            )
            self._dash_pie_ax.set_title("By Category", fontsize=10, fontweight="bold")
        self._dash_pie_fig.tight_layout()
        self._dash_pie_canvas.draw()

    def _refresh_expenses(self) -> None:
        expenses = self._expense_service.get_all()
        # Apply date filter
        from_raw = self._filter_from.get().strip()
        to_raw = self._filter_to.get().strip()
        if from_raw and to_raw:
            try:
                start = parse_date(from_raw)
                end = parse_date(to_raw)
                expenses = [e for e in expenses if start <= e.date <= end]
            except ValueError:
                pass
        for item in self._exp_tree.get_children():
            self._exp_tree.delete(item)
        for exp in expenses:
            self._exp_tree.insert("", "end", values=(
                exp.id, exp.date.isoformat(), exp.category.value,
                format_currency(exp.amount), exp.description
            ))

    def _refresh_summary(self) -> None:
        chart_type = self._chart_type.get()
        self._sum_ax.clear()
        total = self._report_service.grand_total()
        by_cat = self._report_service.total_by_category()
        monthly = self._report_service.monthly_totals()
        # Summary text
        parts = [f"Total: {format_currency(total)}"]
        if by_cat:
            top = max(by_cat, key=by_cat.get)
            parts.append(f"Top: {top.value} ({format_currency(by_cat[top])})")
        self._summary_info.configure(text="  |  ".join(parts))

        if chart_type == "Pie Chart":
            self._draw_summary_pie(by_cat)
        elif chart_type == "Bar Chart":
            self._draw_summary_bar(monthly)
        elif chart_type == "Line Chart":
            self._draw_summary_line(monthly)

        self._sum_fig.tight_layout()
        self._sum_canvas.draw()

    def _draw_summary_pie(self, by_cat: dict) -> None:
        if by_cat:
            labels = [c.value.replace("_", " ").title() for c in by_cat.keys()]
            sizes = [float(v) for v in by_cat.values()]
            colors = [CAT_COLORS[c] for c in by_cat.keys()]
            self._sum_ax.pie(
                sizes, labels=labels, colors=colors,
                autopct="%1.1f%%", startangle=90, textprops={"fontsize": 10}
            )
            self._sum_ax.set_title("Spending by Category", fontsize=13, fontweight="bold")
        else:
            self._sum_ax.text(0.5, 0.5, "No data", ha="center", fontsize=12)

    def _draw_summary_bar(self, monthly: dict) -> None:
        if monthly:
            months = sorted(monthly.keys())
            amounts = [float(monthly[m]) for m in months]
            bars = self._sum_ax.bar(months, amounts, color="#3B82F6", width=0.5)
            for bar, amt in zip(bars, amounts):
                self._sum_ax.text(
                    bar.get_x() + bar.get_width() / 2, bar.get_height(),
                    f"${amt:,.0f}", ha="center", va="bottom", fontsize=9
                )
            self._sum_ax.set_title("Monthly Spending", fontsize=13, fontweight="bold")
            self._sum_ax.set_ylabel("Amount ($)", fontsize=10)
            self._sum_ax.spines[["top", "right"]].set_visible(False)
        else:
            self._sum_ax.text(0.5, 0.5, "No data", ha="center", fontsize=12)

    def _draw_summary_line(self, monthly: dict) -> None:
        if monthly:
            months = sorted(monthly.keys())
            amounts = [float(monthly[m]) for m in months]
            self._sum_ax.plot(months, amounts, "o-", color="#8B5CF6", linewidth=2, markersize=8)
            for i, (m, a) in enumerate(zip(months, amounts)):
                self._sum_ax.annotate(
                    f"${a:,.0f}", (m, a), textcoords="offset points",
                    xytext=(0, 10), ha="center", fontsize=9
                )
            self._sum_ax.set_title("Monthly Trend", fontsize=13, fontweight="bold")
            self._sum_ax.set_ylabel("Amount ($)", fontsize=10)
            self._sum_ax.spines[["top", "right"]].set_visible(False)
            self._sum_ax.grid(axis="y", alpha=0.3)
        else:
            self._sum_ax.text(0.5, 0.5, "No data", ha="center", fontsize=12)

    # ─── Budget Page ─────────────────────────────────────────────────────
    def _build_budget_page(self) -> None:
        page = ctk.CTkFrame(self._content, fg_color="transparent")
        self._pages["Budget"] = page
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            page, text="Budget Settings", font=("Segoe UI", 20, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        # Set budget form
        form = ctk.CTkFrame(page, corner_radius=8)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        ctk.CTkLabel(
            form, text="Set Category Budget", font=("Segoe UI", 13, "bold")
        ).grid(row=0, column=0, columnspan=4, padx=10, pady=(10, 5), sticky="w")
        ctk.CTkLabel(form, text="Category:").grid(
            row=1, column=0, padx=(10, 3), pady=8, sticky="w"
        )
        self._budget_category = ctk.CTkOptionMenu(
            form, values=[c.value for c in Category], width=160
        )
        self._budget_category.grid(row=1, column=1, padx=3, pady=8)
        ctk.CTkLabel(form, text="Limit ($):").grid(
            row=1, column=2, padx=(10, 3), pady=8, sticky="w"
        )
        self._budget_limit = ctk.CTkEntry(
            form, placeholder_text="0.00", width=100
        )
        self._budget_limit.grid(row=1, column=3, padx=3, pady=8)
        ctk.CTkButton(
            form, text="Set Budget", width=110, fg_color="#10B981",
            hover_color="#059669", command=self._set_budget
        ).grid(row=1, column=4, padx=10, pady=8)
        ctk.CTkButton(
            form, text="Remove", width=90, fg_color="#EF4444",
            hover_color="#DC2626", command=self._remove_budget
        ).grid(row=1, column=5, padx=(0, 10), pady=8)

        # Budget status table
        tree_f = ctk.CTkFrame(page, fg_color="transparent")
        tree_f.grid(row=2, column=0, sticky="nsew")
        tree_f.grid_rowconfigure(0, weight=1)
        tree_f.grid_columnconfigure(0, weight=1)
        cols = ("category", "limit", "spent", "percentage", "status")
        self._budget_tree = ttk.Treeview(
            tree_f, columns=cols, show="headings", height=10
        )
        for c, w in zip(cols, (140, 100, 100, 100, 140)):
            self._budget_tree.heading(c, text=c.title())
            self._budget_tree.column(c, width=w)
        self._budget_tree.grid(row=0, column=0, sticky="nsew")

    # ─── Budget Actions ──────────────────────────────────────────────────
    def _set_budget(self) -> None:
        if not self._budget_service:
            messagebox.showwarning("Unavailable", "Budget service not configured.")
            return
        try:
            category = Category(self._budget_category.get())
            limit = parse_amount(self._budget_limit.get())
            self._budget_service.set_budget(category, limit)
            self._budget_limit.delete(0, "end")
            self._refresh_budget()
            messagebox.showinfo("Success", f"Budget set for {category.value}.")
        except (ValueError, ValidationError) as e:
            messagebox.showerror("Error", str(e))

    def _remove_budget(self) -> None:
        if not self._budget_service:
            return
        category = Category(self._budget_category.get())
        self._budget_service.remove_budget(category)
        self._refresh_budget()

    def _refresh_budget(self) -> None:
        if not self._budget_service:
            return
        for item in self._budget_tree.get_children():
            self._budget_tree.delete(item)
        budgets = self._budget_service.get_all_budgets()
        totals = self._report_service.total_by_category()
        for category, config in budgets.items():
            spent = totals.get(category, Decimal("0"))
            pct = (spent / config.limit * 100) if config.limit > 0 else Decimal("0")
            status = self._get_status_label(pct)
            self._budget_tree.insert("", "end", values=(
                category.value,
                format_currency(config.limit),
                format_currency(spent),
                f"{pct:.1f}%",
                status,
            ))

    def _get_status_label(self, percentage: Decimal) -> str:
        """Return a human-readable status based on budget percentage."""
        if percentage >= 100:
            return "EXCEEDED"
        if percentage >= 80:
            return "Nearing limit"
        if percentage >= 50:
            return "Approaching"
        return "On track"

    # ─── Dashboard Alerts ────────────────────────────────────────────────
    def _refresh_alerts(self) -> None:
        """Update budget alert banners on the dashboard."""
        for widget in self._alert_frame.winfo_children():
            widget.destroy()
        if not self._budget_service:
            return
        alerts = self._budget_service.check_alerts()
        for alert in alerts[:3]:
            color = ALERT_COLORS[alert.level]
            label_text = ALERT_LABELS[alert.level]
            text = (
                f"  {label_text}: {alert.category.value} — "
                f"{format_currency(alert.spent)} / {format_currency(alert.limit)} "
                f"({alert.percentage:.0f}%)"
            )
            banner = ctk.CTkLabel(
                self._alert_frame, text=text,
                font=("Segoe UI", 11, "bold"), text_color="white",
                fg_color=color, corner_radius=6, height=28,
                anchor="w", padx=10,
            )
            banner.pack(fill="x", pady=1)
