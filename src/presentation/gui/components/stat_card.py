"""Reusable stat card widget displaying a metric."""

import customtkinter as ctk

from src.presentation.gui import theme


class StatCard(ctk.CTkFrame):
    """Displays a single metric with icon, value, and label."""

    def __init__(
        self, master: ctk.CTkFrame, icon: str, label: str, value: str, **kwargs
    ) -> None:
        super().__init__(master, corner_radius=12, border_width=1, **kwargs)
        self.configure(width=220, height=130)
        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)
        self._build_widgets(icon, label, value)

    def _build_widgets(self, icon: str, label: str, value: str) -> None:
        """Create the icon, value, and label labels."""
        self._icon_label = ctk.CTkLabel(
            self, text=icon, font=(theme.FONT_FAMILY, 28),
        )
        self._icon_label.grid(row=0, column=0, padx=20, pady=(15, 5), sticky="w")
        self._value_label = ctk.CTkLabel(
            self, text=value, font=theme.FONT_HEADING_MD,
        )
        self._value_label.grid(row=1, column=0, padx=20, sticky="w")
        self._label_label = ctk.CTkLabel(
            self, text=label, font=theme.FONT_SMALL,
            text_color=theme.LIGHT["text_secondary"],
        )
        self._label_label.grid(row=2, column=0, padx=20, pady=(0, 15), sticky="w")

    def update_value(self, value: str) -> None:
        """Update the displayed value."""
        self._value_label.configure(text=value)
