"""Dashboard page with summary cards and charts."""

from decimal import Decimal

import customtkinter as ctk

from src.models.expense import Category
from src.presentation.formatters import format_currency
from src.presentation.gui import theme
from src.presentation.gui.components.chart_frame import ChartFrame
from src.presentation.gui.components.stat_card import StatCard
from src.services.expense_service import ExpenseService
from src.services.report_service import ReportService


class DashboardPage(ctk.CTkFrame):
    """Summary dashboard with stat cards and charts."""

    def __init__(
        self, master: ctk.CTkFrame,
        expense_service: ExpenseService,
        report_service: ReportService,
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self._expense_service = expense_service
        self._report_service = report_service
        self.grid_columnconfigure(0, weight=1)
        self._build_header()
        self._build_stat_cards()
        self._build_charts()

    def _build_header(self) -> None:
        """Create the page title."""
        ctk.CTkLabel(
            self, text="Dashboard", font=theme.FONT_HEADING_LG, anchor="w",
        ).grid(row=0, column=0, sticky="w", pady=(0, 20))

    def _build_stat_cards(self) -> None:
        """Create the three summary stat cards."""
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.grid(row=1, column=0, sticky="ew", pady=(0, 20))
        self._total_card = StatCard(
            cards_frame, icon="\U0001F4B5", label="Total Spent", value="$0.00"
        )
        self._total_card.pack(side="left", padx=(0, 15))
        self._count_card = StatCard(
            cards_frame, icon="\U0001F4CB", label="Expenses", value="0"
        )
        self._count_card.pack(side="left", padx=(0, 15))
        self._avg_card = StatCard(
            cards_frame, icon="\U0001F4CA", label="Average", value="$0.00"
        )
        self._avg_card.pack(side="left")

    def _build_charts(self) -> None:
        """Create the pie and bar chart frames."""
        charts_frame = ctk.CTkFrame(self, fg_color="transparent")
        charts_frame.grid(row=2, column=0, sticky="nsew")
        charts_frame.grid_columnconfigure((0, 1), weight=1)
        charts_frame.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._pie_chart = ChartFrame(charts_frame, title="By Category")
        self._pie_chart.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self._bar_chart = ChartFrame(charts_frame, title="Monthly Trend")
        self._bar_chart.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

    def refresh(self) -> None:
        """Reload data and update all widgets."""
        self._update_stat_cards()
        self._update_pie_chart()
        self._update_bar_chart()

    def _update_stat_cards(self) -> None:
        """Refresh stat card values from services."""
        total = self._report_service.grand_total()
        expenses = self._expense_service.get_all()
        count = len(expenses)
        avg = total / count if count > 0 else Decimal("0")
        self._total_card.update_value(format_currency(total))
        self._count_card.update_value(str(count))
        self._avg_card.update_value(format_currency(avg))

    def _update_pie_chart(self) -> None:
        """Render the category breakdown pie chart."""
        data = self._report_service.category_percentage()
        self._pie_chart.clear()
        ax = self._pie_chart.ax
        if not data:
            ax.text(0.5, 0.5, "No data", ha="center", va="center", fontsize=13)
            self._pie_chart.draw()
            return
        labels = [cat.value.replace("_", " ").title() for cat in data.keys()]
        sizes = list(data.values())
        colors = [theme.CATEGORY_COLORS[cat] for cat in data.keys()]
        ax.pie(
            sizes, labels=labels, colors=colors,
            autopct="%1.0f%%", startangle=90, pctdistance=0.8,
            textprops={"fontsize": 9},
        )
        ax.set_title("Spending by Category", fontsize=12, fontweight="bold", pad=10)
        self._pie_chart.draw()

    def _update_bar_chart(self) -> None:
        """Render the monthly spending bar chart."""
        data = self._report_service.monthly_totals()
        self._bar_chart.clear()
        ax = self._bar_chart.ax
        if not data:
            ax.text(0.5, 0.5, "No data", ha="center", va="center", fontsize=13)
            self._bar_chart.draw()
            return
        months = sorted(data.keys())
        amounts = [float(data[m]) for m in months]
        ax.bar(months, amounts, color=theme.LIGHT["primary"], width=0.6)
        ax.set_xlabel("Month", fontsize=10)
        ax.set_ylabel("Amount ($)", fontsize=10)
        ax.set_title("Monthly Spending", fontsize=12, fontweight="bold", pad=10)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(axis="x", rotation=45, labelsize=9)
        self._bar_chart.draw()

    def update_theme(self) -> None:
        """Re-render charts with updated theme colors."""
        self._pie_chart.update_theme()
        self._bar_chart.update_theme()
        self.refresh()
