"""Settings page with theme toggle and app info."""

from typing import Callable

import customtkinter as ctk

from src.presentation.gui import theme


class SettingsPage(ctk.CTkFrame):
    """Application settings: theme toggle and info."""

    def __init__(
        self, master: ctk.CTkFrame, on_theme_change: Callable[[str], None]
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self._on_theme_change = on_theme_change
        self.grid_columnconfigure(0, weight=1)
        self._build_header()
        self._build_appearance_section()
        self._build_about_section()

    def _build_header(self) -> None:
        """Create page title."""
        ctk.CTkLabel(
            self, text="Settings", font=theme.FONT_HEADING_LG, anchor="w",
        ).grid(row=0, column=0, sticky="w", pady=(0, 30))

    def _build_appearance_section(self) -> None:
        """Create the appearance/theme section."""
        section = ctk.CTkFrame(self, corner_radius=12)
        section.grid(row=1, column=0, sticky="ew", pady=(0, 20))
        section.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            section, text="Appearance", font=theme.FONT_HEADING_MD, anchor="w",
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        ctk.CTkLabel(
            section, text="Choose your preferred theme mode",
            font=theme.FONT_BODY, anchor="w",
        ).grid(row=1, column=0, padx=20, pady=(0, 15), sticky="w")
        current = ctk.get_appearance_mode().lower()
        self._theme_var = ctk.StringVar(value=current.capitalize())
        self._theme_selector = ctk.CTkSegmentedButton(
            section, values=["Light", "Dark", "System"],
            variable=self._theme_var,
            font=theme.FONT_BODY,
            command=self._handle_theme_change,
        )
        self._theme_selector.grid(row=2, column=0, padx=20, pady=(0, 25), sticky="w")

    def _build_about_section(self) -> None:
        """Create the about/info section."""
        section = ctk.CTkFrame(self, corner_radius=12)
        section.grid(row=2, column=0, sticky="ew")
        section.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            section, text="About", font=theme.FONT_HEADING_MD, anchor="w",
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        info_lines = [
            "Travel Expense Tracker v1.0",
            "Built with Python + CustomTkinter",
            "Data stored in: data/expenses.csv",
        ]
        for i, line in enumerate(info_lines):
            ctk.CTkLabel(
                section, text=line, font=theme.FONT_BODY, anchor="w",
            ).grid(row=i + 1, column=0, padx=20, pady=(0, 5), sticky="w")
        ctk.CTkLabel(section, text="").grid(row=len(info_lines) + 1, column=0, pady=10)

    def _handle_theme_change(self, value: str) -> None:
        """Notify the app of a theme change."""
        self._on_theme_change(value.lower())

    def refresh(self) -> None:
        """No dynamic data to reload."""
        pass
