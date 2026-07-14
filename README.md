# Travel Expense Tracker

A desktop application for tracking and managing travel expenses, built with Python 3.12 and CustomTkinter.

## Features

- **Modern Desktop GUI** with sidebar navigation and professional design
- **Dashboard** with summary cards (total, count, average) and interactive charts
- **Add/Edit/Delete expenses** via modal forms with inline validation
- **Filter** by category or date range
- **Visual reports** — pie chart (category breakdown), bar chart (monthly trends)
- **Light/Dark mode** toggle with full theme support
- **CLI mode** still available for terminal usage

## Installation

```bash
cd "Travel Expense"

# Install dependencies
pip install -r requirements.txt

# Install dev/test dependencies
pip install -r requirements-dev.txt
```

## Usage

### Desktop GUI (recommended)

```bash
python main_gui.py
```

Launches the full desktop application with:
- Sidebar navigation (Dashboard, Expenses, Reports, Settings)
- Interactive charts powered by Matplotlib
- Dark mode by default (configurable in Settings)

### CLI Mode

```bash
python main.py
```

Launches the original interactive terminal menu.

### Adding an Expense

In the GUI, click "+ Add New" on the Expenses page and fill in:
- **Amount** — a positive number (e.g. `45.50`)
- **Category** — one of: TRANSPORT, ACCOMMODATION, MEALS, ENTERTAINMENT, OFFICE_SUPPLIES, COMMUNICATION, OTHER
- **Description** — free-text description
- **Date** — in YYYY-MM-DD format (e.g. `2026-07-14`)

### Storage

All data is persisted to `data/expenses.csv` (created automatically on first run).

## Architecture

Layered architecture with clear separation of concerns:

```
src/
├── models/          # Data structures (Expense dataclass, Category enum)
├── data/            # CSV persistence (ExpenseRepository)
├── services/        # Business logic (ExpenseService, ReportService)
└── presentation/
    ├── cli.py       # Terminal interface
    ├── validators.py # Input parsing (shared)
    ├── formatters.py # Display formatting (shared)
    └── gui/         # Desktop GUI (CustomTkinter)
        ├── app.py         # Main window + sidebar
        ├── theme.py       # Colors, fonts, palettes
        ├── components/    # Reusable widgets
        └── pages/         # Dashboard, Expenses, Reports, Settings
```

- **Presentation** → calls **Service** → calls **Data**
- Each layer only depends on the one below it
- GUI and CLI share the same service layer and validators

## Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=src --cov-report=term-missing

# Run a specific test
pytest tests/test_expense_service.py::TestAddExpense::test_add_returns_expense
```

## Dependencies

| Package | Purpose |
|---------|---------|
| customtkinter | Modern themed GUI widgets with dark/light mode |
| matplotlib | Pie and bar charts |
| Pillow | Image handling (required by CustomTkinter) |

## Categories

| Category | Description |
|----------|-------------|
| TRANSPORT | Taxis, flights, trains, fuel |
| ACCOMMODATION | Hotels, Airbnb |
| MEALS | Breakfast, lunch, dinner |
| ENTERTAINMENT | Events, activities |
| OFFICE_SUPPLIES | Stationery, equipment |
| COMMUNICATION | Phone, internet |
| OTHER | Miscellaneous |
