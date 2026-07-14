"""Modal confirmation dialog."""

from typing import Callable

import customtkinter as ctk

from src.presentation.gui import theme


class ConfirmDialog(ctk.CTkToplevel):
    """A modal yes/no confirmation dialog."""

    def __init__(
        self, master: ctk.CTk, title: str, message: str,
        on_confirm: Callable[[], None],
    ) -> None:
        super().__init__(master)
        self._parent = master
        self._on_confirm = on_confirm
        self.title(title)
        self.geometry("400x180")
        self.resizable(False, False)
        self._build_widgets(message)
        self.after(100, self._finalize)

    def _finalize(self) -> None:
        """Apply transient, grab, and center after rendering."""
        self.transient(self._parent)
        self.grab_set()
        self.lift()
        self.focus_force()
        self._center_on_parent(self._parent)

    def _build_widgets(self, message: str) -> None:
        """Create message label and action buttons."""
        self.grid_columnconfigure(0, weight=1)
        msg_label = ctk.CTkLabel(
            self, text=message, font=theme.FONT_BODY, wraplength=350,
        )
        msg_label.grid(row=0, column=0, padx=30, pady=(30, 20))
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=1, column=0, pady=(0, 20))
        ctk.CTkButton(
            btn_frame, text="Cancel", font=theme.FONT_BODY,
            width=100, fg_color="gray", hover_color="darkgray",
            command=self.destroy,
        ).pack(side="left", padx=10)
        ctk.CTkButton(
            btn_frame, text="Delete", font=theme.FONT_BODY,
            width=100, fg_color=theme.LIGHT["danger"],
            hover_color=theme.LIGHT["danger_hover"],
            command=self._confirm,
        ).pack(side="left", padx=10)

    def _confirm(self) -> None:
        """Execute the confirmation callback and close."""
        self._on_confirm()
        self.destroy()

    def _center_on_parent(self, parent: ctk.CTk) -> None:
        """Position the dialog centered over the parent window."""
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 400) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 180) // 2
        self.geometry(f"+{x}+{y}")
