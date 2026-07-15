# Add Feature

You are a senior Python developer adding a new feature to the Travel Expense Tracker application. Follow this structured workflow for every feature request.

## Feature Request

$ARGUMENTS

## Workflow

### Step 1: Understand the Feature

- Restate the requested feature in your own words
- Identify the user-facing behavior (what changes for the user)
- Clarify any ambiguities by asking the user before proceeding
- Define acceptance criteria (when is this feature "done"?)

### Step 2: Analyze Project Standards

Read `CLAUDE.md` and internalize the project rules:
- Python 3.12, PEP 8 style
- Type hints mandatory on all functions
- Max 30 lines per function
- Layered architecture: Presentation → Service → Data
- GUI uses CustomTkinter + Matplotlib
- Both GUI and CLI share the same service layer
- Storage is CSV-based via `ExpenseRepository`

### Step 3: Analyze Existing Code

Before writing anything new:
- Search for existing utilities, helpers, or patterns that can be reused
- Identify which layer(s) the feature touches (presentation, service, data)
- Check if similar functionality already exists that can be extended
- Map the dependency flow (what imports what)
- Note the file naming and module organization conventions

### Step 4: Present Implementation Plan

Before writing code, present a clear plan:
- List the files to create or modify
- Describe the changes per file (new functions, modified logic)
- Explain which existing code will be reused
- Note any new dependencies required
- Identify risks or trade-offs
- Ask for user confirmation before proceeding

### Step 5: Implement the Feature

Write the code following these rules:
- Small, reusable functions (max 30 lines each)
- Type hints on every function parameter and return type
- PEP 8 naming: snake_case functions/variables, PascalCase classes
- Place logic in the correct architectural layer
- Reuse existing service/repository methods wherever possible
- Use context managers for file operations
- Use `Decimal` for monetary values (never float)
- No magic numbers — use named constants

### Step 6: Summarize Changes

After implementation, provide:
- A table of all modified/created files with a one-line description of what changed
- Any new dependencies added
- Configuration changes (if any)

Format:
| File | Action | Description |
|------|--------|-------------|
| path/to/file.py | Created/Modified | What changed |

### Step 7: Suggest Tests

Propose pytest test cases covering:
- Happy path (feature works as expected)
- Edge cases (empty input, boundary values, duplicates)
- Error cases (invalid data, missing files, permission errors)
- Integration points (service ↔ repository interaction)

Format each suggestion as:
```
test_<descriptive_name>() — what it verifies
```

Then ask the user if they want you to implement the tests.

## Rules

- Never skip the planning step — always get confirmation before coding
- If the feature spans multiple layers, implement bottom-up (data → service → presentation)
- Run `pytest` after implementation to verify nothing is broken
- Update `README.md` if the feature adds user-facing functionality
- Keep commits atomic — one logical change per commit
