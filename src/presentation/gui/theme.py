"""Color palettes, fonts, and theme utilities."""

from src.models.expense import Category


FONT_FAMILY = "Segoe UI"
FONT_HEADING_LG = (FONT_FAMILY, 24, "bold")
FONT_HEADING_MD = (FONT_FAMILY, 18, "bold")
FONT_HEADING_SM = (FONT_FAMILY, 14, "bold")
FONT_BODY = (FONT_FAMILY, 13)
FONT_SMALL = (FONT_FAMILY, 11)
FONT_MONO = ("Consolas", 13)

SIDEBAR_BG = "#1B2838"
SIDEBAR_ACTIVE = "#2E4057"
SIDEBAR_TEXT = "#E8ECF0"
SIDEBAR_HOVER = "#243447"

LIGHT = {
    "bg": "#F8F9FA",
    "surface": "#FFFFFF",
    "primary": "#2563EB",
    "primary_hover": "#1D4ED8",
    "success": "#10B981",
    "warning": "#F59E0B",
    "danger": "#EF4444",
    "danger_hover": "#DC2626",
    "text": "#1F2937",
    "text_secondary": "#6B7280",
    "border": "#E5E7EB",
    "row_alt": "#F3F4F6",
}

DARK = {
    "bg": "#111827",
    "surface": "#1F2937",
    "primary": "#3B82F6",
    "primary_hover": "#2563EB",
    "success": "#34D399",
    "warning": "#FBBF24",
    "danger": "#F87171",
    "danger_hover": "#EF4444",
    "text": "#F9FAFB",
    "text_secondary": "#9CA3AF",
    "border": "#374151",
    "row_alt": "#283548",
}

CATEGORY_COLORS = {
    Category.TRANSPORT: "#3B82F6",
    Category.ACCOMMODATION: "#8B5CF6",
    Category.MEALS: "#F59E0B",
    Category.ENTERTAINMENT: "#EC4899",
    Category.OFFICE_SUPPLIES: "#10B981",
    Category.COMMUNICATION: "#06B6D4",
    Category.OTHER: "#6B7280",
}


def get_palette(mode: str) -> dict[str, str]:
    """Return the color palette for the given mode ('light' or 'dark')."""
    return LIGHT if mode == "light" else DARK


def get_chart_colors(mode: str) -> dict[str, str]:
    """Return matplotlib styling colors for current theme."""
    palette = get_palette(mode)
    return {
        "figure.facecolor": palette["surface"],
        "axes.facecolor": palette["surface"],
        "text.color": palette["text"],
        "axes.labelcolor": palette["text_secondary"],
        "xtick.color": palette["text_secondary"],
        "ytick.color": palette["text_secondary"],
    }
