"""Wrapper for embedding Matplotlib figures in CustomTkinter."""

import tkinter as tk

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from src.presentation.gui import theme


class ChartFrame(ctk.CTkFrame):
    """Embeds a Matplotlib figure with theme-aware styling."""

    def __init__(
        self, master: ctk.CTkFrame, title: str = "",
        figsize: tuple[float, float] = (5, 3.5), **kwargs
    ) -> None:
        super().__init__(master, corner_radius=12, **kwargs)
        self._title = title
        self._fig = Figure(figsize=figsize, dpi=100)
        self._ax = self._fig.add_subplot(111)
        self._fig.subplots_adjust(bottom=0.2)
        self._apply_theme()
        self._inner = tk.Frame(self, bg=self._get_bg_color())
        self._inner.pack(fill="both", expand=True, padx=10, pady=10)
        self._mpl_canvas = FigureCanvasTkAgg(self._fig, master=self._inner)
        self._mpl_canvas.get_tk_widget().pack(fill="both", expand=True)

    @property
    def ax(self):
        """Return the matplotlib Axes for plotting."""
        return self._ax

    @property
    def fig(self) -> Figure:
        """Return the matplotlib Figure."""
        return self._fig

    def clear(self) -> None:
        """Clear the axes for redrawing."""
        self._ax.clear()

    def draw(self) -> None:
        """Refresh the canvas after plotting."""
        self._fig.tight_layout()
        self._mpl_canvas.draw()

    def _get_bg_color(self) -> str:
        """Get background color based on current theme."""
        mode = ctk.get_appearance_mode().lower()
        palette = theme.get_palette(mode)
        return palette["surface"]

    def _apply_theme(self) -> None:
        """Set figure colors based on current appearance mode."""
        mode = ctk.get_appearance_mode().lower()
        colors = theme.get_chart_colors(mode)
        self._fig.set_facecolor(colors["figure.facecolor"])
        self._ax.set_facecolor(colors["axes.facecolor"])

    def update_theme(self) -> None:
        """Re-apply theme colors and redraw."""
        self._apply_theme()
        bg = self._get_bg_color()
        self._inner.configure(bg=bg)
        self._mpl_canvas.draw()
