# Python Code Review — Scoring Rubric

Detailed calibration criteria for each dimension. Use this to assign consistent, objective scores.

## Weight Rationale

| Dimension | Weight | Why |
|-----------|--------|-----|
| PEP 8 Compliance | 10% | Important but largely automatable with tools |
| Type Hints | 15% | Mandatory project rule; catches bugs at analysis time |
| Function Complexity | 20% | Core maintainability; project enforces 30-line limit |
| Error Handling | 20% | Critical for reliability in data/file-handling code |
| Logging | 10% | Operational necessity but lower priority than correctness |
| Exception Handling | 10% | Architectural concern; proper exception design |
| Readability | 15% | Essential for team collaboration and maintenance |

## PEP 8 Compliance (10%)

| Score | Criteria |
|-------|----------|
| 10 | Zero violations. Perfect formatting throughout. |
| 8-9 | 1-2 minor spacing/whitespace issues. |
| 6-7 | Several formatting issues but consistent style overall. |
| 4-5 | Inconsistent style. Mix of conventions. |
| 2-3 | Significant violations throughout. |
| 1 | No adherence to PEP 8. |

**Checklist:**
- Line length max 88 chars (Black-compatible)
- snake_case functions/variables, PascalCase classes, UPPER_CASE constants
- Import groups: stdlib > third-party > local (blank line between)
- Two blank lines before top-level definitions
- One blank line between methods
- Spaces around `=` in assignments, around operators
- No trailing whitespace

## Type Hints (15%)

| Score | Criteria |
|-------|----------|
| 10 | Every parameter and return type annotated. Modern syntax. Complex generics correct. |
| 8-9 | All functions fully annotated. Minor gaps in complex types. |
| 6-7 | Most functions annotated. Some missing returns or legacy syntax (`Optional`, `List`). |
| 4-5 | Partial coverage. Several functions lack annotations. |
| 2-3 | Minimal hints. Only obvious cases annotated. |
| 1 | No type hints present. |

**Checklist:**
- Every parameter has a type annotation
- Every function has a return type (including `-> None`)
- `X | None` not `Optional[X]` (Python 3.10+ syntax)
- `list[X]`, `dict[K, V]` not `List[X]`, `Dict[K, V]`
- `TypeVar`/`Protocol` where appropriate
- No bare `Any` without a justifying comment

## Function Complexity (20%)

| Score | Criteria |
|-------|----------|
| 10 | All functions under 15 lines. Single responsibility. Max 2 nesting levels. |
| 8-9 | All under 30 lines. Clear purpose. Occasional 3-level nesting. |
| 6-7 | Most under 30 lines. 1-2 slightly over. |
| 4-5 | Several over 30 lines. Mixed responsibilities. |
| 2-3 | Many 50+ line functions. Deep nesting. God functions. |
| 1 | Monolithic functions. No decomposition. |

**Checklist:**
- Lines per function (hard limit: 30 per project rules)
- Cyclomatic complexity (count branches: if/elif/else/for/while/except/and/or)
- Nesting depth (max 3 recommended)
- Single Responsibility adherence
- Parameter count (flag > 5)
- Helper function extraction where appropriate

## Error Handling (20%)

| Score | Criteria |
|-------|----------|
| 10 | All failure modes addressed. Context managers. Custom exceptions with context. |
| 8-9 | Good coverage. Specific exceptions. Minor edge-case gaps. |
| 6-7 | Basic handling present. Some bare/broad catches. |
| 4-5 | Inconsistent. Some operations unprotected. |
| 2-3 | Minimal try/except. App would crash on errors. |
| 1 | No error handling whatsoever. |

**Checklist:**
- No bare `except:` (must name exception type)
- No `except Exception:` unless re-raising
- `with` statements for files, connections, locks
- `raise ... from e` for exception chaining
- Input validation at boundaries
- Graceful degradation vs hard crashes
- finally/cleanup blocks where needed

## Logging (10%)

| Score | Criteria |
|-------|----------|
| 10 | Proper logging module. Correct levels. Structured messages. No secrets. |
| 8-9 | Good logging, minor level mismatches. |
| 6-7 | Basic logging present. Some leftover `print()` debug statements. |
| 4-5 | Mix of print() and logging. |
| 2-3 | Mostly print(). No structured logging. |
| 1 | No logging or operational output. |

**Checklist:**
- `logging` module (not print for production)
- Module-level: `logger = logging.getLogger(__name__)`
- Correct levels: DEBUG (dev), INFO (ops), WARNING (degraded), ERROR (failure), CRITICAL (fatal)
- Lazy formatting: `logger.info("Expense %d", id)` not f-strings
- No passwords, tokens, or PII in log messages
- Contextual messages (include relevant IDs, states)

## Exception Handling (10%)

| Score | Criteria |
|-------|----------|
| 10 | Custom hierarchy. Documented raises. Clear recoverable/fatal distinction. |
| 8-9 | Good custom exceptions. Most raises documented. |
| 6-7 | Some custom exceptions. Basic patterns correct. |
| 4-5 | Generic exceptions. Missing failure documentation. |
| 2-3 | Exceptions as flow control. Silent swallowing. |
| 1 | No exception design. Bare raises with no context. |

**Checklist:**
- Custom exception classes for domain errors (e.g., `ExpenseNotFoundError`)
- Inheritance from appropriate base (`ValueError`, `RuntimeError`, etc.)
- Docstring documents what exceptions a function raises
- Never `except: pass` (silent swallowing)
- Exception messages include actionable context
- Preserves stack trace on re-raise

## Readability (15%)

| Score | Criteria |
|-------|----------|
| 10 | Self-documenting. Excellent docstrings. A joy to read. |
| 8-9 | Good naming. Docstrings on public API. Minor improvements possible. |
| 6-7 | Mostly readable. Some unclear names or missing docstrings. |
| 4-5 | Requires effort. Sparse documentation. |
| 2-3 | Confusing logic. Cryptic names. No documentation. |
| 1 | Incomprehensible without reverse-engineering. |

**Checklist:**
- Docstrings on all public functions/classes/modules
- Consistent docstring style (Google or NumPy)
- Meaningful names (no `x`, `tmp`, `data` without context)
- Comments explain "why" not "what"
- Public methods before private (`_method`)
- Named constants instead of magic numbers/strings
- Appropriate use of dataclasses, enums, NamedTuple

## Grade Thresholds

| Grade | Range | Meaning |
|-------|-------|---------|
| A+ | 9.5-10.0 | Exceptional. Reference-quality code. |
| A | 9.0-9.4 | Excellent. Production-ready, minimal issues. |
| B+ | 8.0-8.9 | Good. Solid with minor improvements possible. |
| B | 7.0-7.9 | Above average. Some issues but sound. |
| C+ | 6.0-6.9 | Acceptable. Needs improvement but functional. |
| C | 5.0-5.9 | Below average. Several issues to address. |
| D | 3.0-4.9 | Poor. Significant rework required. |
| F | < 3.0 | Failing. Fundamental problems throughout. |

## Project-Specific Considerations

This project (Travel Expense Tracker) has architectural expectations to check:

- **Layer violations**: presentation must not import from data layer directly
- **Repository pattern**: data access goes through `ExpenseRepository`
- **Monetary values**: must use `Decimal`, never `float`
- **CSV resources**: file handles must use context managers
- **Service layer**: business logic belongs in services, not GUI callbacks
- **Shared services**: GUI and CLI must use the same service methods
