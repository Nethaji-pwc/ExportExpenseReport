"""Output formatting utilities for terminal display."""

from decimal import Decimal

from src.models.expense import Category, Expense


def format_currency(amount: Decimal) -> str:
    """Format a decimal amount as currency string."""
    return f"${amount:,.2f}"


def format_expense_table(expenses: list[Expense]) -> str:
    """Format a list of expenses as a text table."""
    if not expenses:
        return "No expenses found."
    header = f"{'ID':<5}{'Date':<12}{'Category':<16}{'Amount':>10}  {'Description'}"
    separator = "-" * 70
    lines = [separator, header, separator]
    for e in expenses:
        lines.append(
            f"{e.id:<5}{e.date.isoformat():<12}{e.category.value:<16}"
            f"{format_currency(e.amount):>10}  {e.description}"
        )
    lines.append(separator)
    lines.append(f"Total: {len(expenses)} expense(s)")
    return "\n".join(lines)


def format_category_summary(totals: dict[Category, Decimal]) -> str:
    """Format category totals as a summary table."""
    if not totals:
        return "No expenses to summarize."
    lines = ["-" * 40, f"{'Category':<20}{'Total':>10}", "-" * 40]
    for category, amount in sorted(totals.items(), key=lambda x: x[1], reverse=True):
        lines.append(f"{category.value:<20}{format_currency(amount):>10}")
    lines.append("-" * 40)
    grand = sum(totals.values(), Decimal("0"))
    lines.append(f"{'GRAND TOTAL':<20}{format_currency(grand):>10}")
    return "\n".join(lines)


def format_monthly_summary(totals: dict[str, Decimal]) -> str:
    """Format monthly totals as a summary table."""
    if not totals:
        return "No expenses to summarize."
    lines = ["-" * 30, f"{'Month':<15}{'Total':>10}", "-" * 30]
    for month in sorted(totals.keys()):
        lines.append(f"{month:<15}{format_currency(totals[month]):>10}")
    lines.append("-" * 30)
    return "\n".join(lines)


def format_category_list() -> str:
    """Format available categories for user display."""
    return ", ".join(c.value for c in Category)
