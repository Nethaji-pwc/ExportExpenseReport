"""Labeled form input field with error display."""

import customtkinter as ctk

from src.presentation.gui import theme


class FormField(ctk.CTkFrame):
    """A labeled input field with optional error message."""

    def __init__(
        self, master: ctk.CTkFrame, label: str,
        placeholder: str = "", **kwargs,
    ) -> None:
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self._build_widgets(label, placeholder)

    def _build_widgets(self, label: str, placeholder: str) -> None:
        """Create label, entry, and error widgets."""
        self._label = ctk.CTkLabel(
            self, text=label, font=theme.FONT_HEADING_SM, anchor="w",
        )
        self._label.grid(row=0, column=0, sticky="w", pady=(0, 4))
        self._entry = ctk.CTkEntry(
            self, placeholder_text=placeholder,
            font=theme.FONT_BODY, height=38, corner_radius=8,
        )
        self._entry.grid(row=1, column=0, sticky="ew")
        self._error_label = ctk.CTkLabel(
            self, text="", font=theme.FONT_SMALL,
            text_color=theme.LIGHT["danger"], anchor="w",
        )
        self._error_label.grid(row=2, column=0, sticky="w", pady=(2, 0))

    def get_value(self) -> str:
        """Return the current entry text."""
        return self._entry.get()

    def set_value(self, value: str) -> None:
        """Set the entry text."""
        self._entry.delete(0, "end")
        self._entry.insert(0, value)

    def show_error(self, message: str) -> None:
        """Display an error message below the field."""
        self._error_label.configure(text=message)

    def clear_error(self) -> None:
        """Hide the error message."""
        self._error_label.configure(text="")

    def clear(self) -> None:
        """Clear the entry and any error."""
        self._entry.delete(0, "end")
        self.clear_error()
