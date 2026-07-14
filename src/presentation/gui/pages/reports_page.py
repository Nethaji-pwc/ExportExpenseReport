"""Reports page with full-size charts."""

from decimal import Decimal

import customtkinter as ctk

from src.models.expense import Category
from src.presentation.formatters import format_currency
from src.presentation.gui import theme
from src.presentation.gui.components.chart_frame import ChartFrame
from src.services.report_service import ReportService


class ReportsPage(ctk.CTkFrame):
    """Full-size charts and summary reports."""

    def __init__(
        self, master: ctk.CTkFrame, report_service: ReportService
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self._report_service = report_service
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self._build_header()
        self._build_charts()
        self._build_summary()

    def _build_header(self) -> None:
        """Create page title."""
        ctk.CTkLabel(
            self, text="Reports", font=theme.FONT_HEADING_LG, anchor="w",
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 20))

    def _build_charts(self) -> None:
        """Create pie and bar chart frames."""
        self._pie_chart = ChartFrame(self, title="Category Breakdown", figsize=(5.5, 4))
        self._pie_chart.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        self._bar_chart = ChartFrame(self, title="Monthly Trend", figsize=(5.5, 4))
        self._bar_chart.grid(row=1, column=1, sticky="nsew", padx=(10, 0))

    def _build_summary(self) -> None:
        """Create the summary text section below charts."""
        self._summary_label = ctk.CTkLabel(
            self, text="", font=theme.FONT_BODY, anchor="w", justify="left",
        )
        self._summary_label.grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(15, 0)
        )

    def refresh(self) -> None:
        """Reload data and render charts."""
        self._render_pie_chart()
        self._render_bar_chart()
        self._render_summary()

    def _render_pie_chart(self) -> None:
        """Draw the category breakdown pie chart."""
        data = self._report_service.category_percentage()
        self._pie_chart.clear()
        ax = self._pie_chart.ax
        if not data:
            ax.text(0.5, 0.5, "No data yet", ha="center", va="center", fontsize=13)
            self._pie_chart.draw()
            return
        labels = [cat.value.replace("_", " ").title() for cat in data.keys()]
        sizes = list(data.values())
        colors = [theme.CATEGORY_COLORS[cat] for cat in data.keys()]
        wedges, texts, autotexts = ax.pie(
            sizes, labels=labels, colors=colors,
            autopct="%1.1f%%", startangle=90, pctdistance=0.8,
            textprops={"fontsize": 10},
        )
        ax.set_title("Spending by Category", fontsize=13, fontweight="bold", pad=12)
        self._pie_chart.draw()

    def _render_bar_chart(self) -> None:
        """Draw the monthly spending bar chart."""
        data = self._report_service.monthly_totals()
        self._bar_chart.clear()
        ax = self._bar_chart.ax
        if not data:
            ax.text(0.5, 0.5, "No data yet", ha="center", va="center", fontsize=13)
            self._bar_chart.draw()
            return
        months = sorted(data.keys())
        amounts = [float(data[m]) for m in months]
        bars = ax.bar(months, amounts, color=theme.LIGHT["primary"], width=0.5)
        for bar, amount in zip(bars, amounts):
            ax.text(
                bar.get_x() + bar.get_width() / 2, bar.get_height() + max(amounts) * 0.02,
                f"${amount:,.0f}", ha="center", va="bottom", fontsize=9,
            )
        ax.set_xlabel("Month", fontsize=11)
        ax.set_ylabel("Amount ($)", fontsize=11)
        ax.set_title("Monthly Spending", fontsize=13, fontweight="bold", pad=12)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(axis="x", rotation=45, labelsize=9)
        self._bar_chart.draw()

    def _render_summary(self) -> None:
        """Update the summary text."""
        total = self._report_service.grand_total()
        by_cat = self._report_service.total_by_category()
        monthly = self._report_service.monthly_totals()
        lines = [f"Grand Total: {format_currency(total)}"]
        if by_cat:
            top_cat = max(by_cat, key=by_cat.get)
            lines.append(f"Top Category: {top_cat.value} ({format_currency(by_cat[top_cat])})")
        if monthly:
            top_month = max(monthly, key=monthly.get)
            lines.append(f"Highest Month: {top_month} ({format_currency(monthly[top_month])})")
        self._summary_label.configure(text="   |   ".join(lines))

    def update_theme(self) -> None:
        """Re-render charts with updated theme."""
        self._pie_chart.update_theme()
        self._bar_chart.update_theme()
        self.refresh()
