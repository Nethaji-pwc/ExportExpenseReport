# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Travel Expense — Python application for managing travel expenses.

## Language & Runtime

- Python 3.12
- PEP 8 style
- Type hints mandatory on all functions

## Build & Run

```bash
pip install -r requirements.txt
python main_gui.py   # Desktop GUI (recommended)
python main.py       # CLI mode
```

## Test

```bash
pytest
pytest tests/test_specific.py::test_name  # single test
```

Always run pytest after any code modification.

## Architecture

Layered Architecture:
- **Presentation layer** — Desktop GUI (CustomTkinter) + CLI
  - `src/presentation/gui/` — pages, components, theme
  - `src/presentation/cli.py` — terminal interface
- **Service layer** — business logic (ExpenseService, ReportService)
- **Data layer** — CSV-based storage (ExpenseRepository)

GUI uses CustomTkinter + Matplotlib for charts. Both GUI and CLI share the same service layer.

Storage: all persistent data uses CSV files.

## Code Standards

- Small, reusable functions (max 30 lines per function)
- Always explain code before changing it
- Update README.md whenever features change
