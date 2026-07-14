"""Main application window with sidebar navigation."""

import customtkinter as ctk

from src.presentation.gui import theme
from src.presentation.gui.pages.dashboard_page import DashboardPage
from src.presentation.gui.pages.expenses_page import ExpensesPage
from src.presentation.gui.pages.reports_page import ReportsPage
from src.presentation.gui.pages.settings_page import SettingsPage
from src.services.expense_service import ExpenseService
from src.services.report_service import ReportService


NAV_ITEMS = [
    ("dashboard", "\U0001F4CA  Dashboard"),
    ("expenses", "\U0001F4B0  Expenses"),
    ("reports", "\U0001F4C8  Reports"),
    ("settings", "⚙️  Settings"),
]


class App(ctk.CTk):
    """Main application window with sidebar and page routing."""

    def __init__(
        self, expense_service: ExpenseService, report_service: ReportService
    ) -> None:
        super().__init__()
        self._expense_service = expense_service
        self._report_service = report_service
        self._current_page: str = ""
        self._nav_buttons: dict[str, ctk.CTkButton] = {}
        self._configure_window()
        self._build_sidebar()
        self._build_pages()
        self._navigate_to("dashboard")

    def _configure_window(self) -> None:
        """Set window title, size, and grid layout."""
        self.title("Travel Expense Tracker")
        self.geometry("1280x780")
        self.minsize(1100, 700)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

    def _build_sidebar(self) -> None:
        """Create the left navigation sidebar."""
        sidebar = ctk.CTkFrame(
            self, width=220, corner_radius=0,
            fg_color=theme.SIDEBAR_BG,
        )
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)
        self._add_sidebar_logo(sidebar)
        self._add_nav_buttons(sidebar)

    def _add_sidebar_logo(self, sidebar: ctk.CTkFrame) -> None:
        """Add application title to the sidebar top."""
        logo_label = ctk.CTkLabel(
            sidebar, text="\U0001F4BC Travel Expense",
            font=theme.FONT_HEADING_SM,
            text_color=theme.SIDEBAR_TEXT,
        )
        logo_label.pack(pady=(30, 40), padx=20)

    def _add_nav_buttons(self, sidebar: ctk.CTkFrame) -> None:
        """Add navigation buttons to the sidebar."""
        for page_name, label in NAV_ITEMS:
            btn = ctk.CTkButton(
                sidebar, text=label, font=theme.FONT_BODY,
                fg_color="transparent", text_color=theme.SIDEBAR_TEXT,
                hover_color=theme.SIDEBAR_HOVER,
                anchor="w", height=42,
                command=lambda name=page_name: self._navigate_to(name),
            )
            btn.pack(fill="x", padx=12, pady=4)
            self._nav_buttons[page_name] = btn

    def _build_pages(self) -> None:
        """Instantiate all page frames."""
        self._content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._content_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self._content_frame.grid_columnconfigure(0, weight=1)
        self._content_frame.grid_rowconfigure(0, weight=1)
        self._pages: dict[str, ctk.CTkFrame] = {
            "dashboard": DashboardPage(
                self._content_frame, self._expense_service, self._report_service
            ),
            "expenses": ExpensesPage(
                self._content_frame, self._expense_service
            ),
            "reports": ReportsPage(
                self._content_frame, self._report_service
            ),
            "settings": SettingsPage(
                self._content_frame, self._on_theme_change
            ),
        }

    def _navigate_to(self, page_name: str) -> None:
        """Switch the visible page and highlight the active nav button."""
        if page_name == self._current_page:
            return
        if self._current_page and self._current_page in self._pages:
            self._pages[self._current_page].grid_remove()
        page = self._pages[page_name]
        page.grid(row=0, column=0, sticky="nsew")
        page.refresh()
        self._current_page = page_name
        self._update_nav_highlight(page_name)

    def _update_nav_highlight(self, active: str) -> None:
        """Update sidebar button colors to show active page."""
        for name, btn in self._nav_buttons.items():
            if name == active:
                btn.configure(fg_color=theme.SIDEBAR_ACTIVE)
            else:
                btn.configure(fg_color="transparent")

    def _on_theme_change(self, mode: str) -> None:
        """Handle theme mode change from settings page."""
        ctk.set_appearance_mode(mode)
        for page in self._pages.values():
            if hasattr(page, "update_theme"):
                page.update_theme()
