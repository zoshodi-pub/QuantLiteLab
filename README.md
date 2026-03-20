# QuantLiteLab

A functional, strongly-typed command-line tool for portfolio risk metric analysis.

## Problem Statement

Build a command-line tool in Python that:

1. **Reads CSV input** -- a sample file with historical daily returns for 20 fictional assets over ~2 years (columns: `date`, `asset_01_return`, ..., `asset_20_return`).
2. **Computes risk metrics** -- portfolio variance, Sharpe ratio, and max drawdown using functional transformations (immutable data structures, pure functions, higher-order functions like map/reduce for aggregations).
3. **Accepts user input** -- asset weights via command-line arguments.
4. **Outputs JSON** -- structured results with all computed metrics and validation checks.
5. **Optionally persists** -- results to SQLite via `--store` flag.

## Functional Programming Principles

- **Immutability**: All data models are frozen (Pydantic `frozen=True`). No side effects in computation functions.
- **Composability**: The pipeline chains pure functions: `discover -> ingest -> transform -> solve -> eval -> project`.
- **No loops**: Aggregations use `map`, `reduce`, list comprehensions, and pandas vectorized operations.
- **Monadic error handling**: `dry-python/returns` (`Result`, `Success`, `Failure`) for typed error propagation -- no bare try/except in core logic.
- **Test-driven**: Comprehensive `pytest` suite covering edge cases (invalid weights, zero returns, missing data, single-asset portfolios).

## Quick Start

```bash
# Install dependencies
just install

# Run with equal weights (default)
just run

# Run with custom weights
just run-weighted "0.1,0.05,0.05,0.1,0.05,0.05,0.1,0.05,0.05,0.1,0.05,0.05,0.05,0.03,0.03,0.02,0.02,0.02,0.02,0.01"

# Run with SQLite persistence
just run-store

# Run tests
just test

# Full CI sweep (validate + test + run)
just ci
```

Or directly via `uv`:

```bash
uv sync
uv run quantlite data/sample_portfolio.csv --help
```

## Commands (`just`)

| Command | Description |
|---------|-------------|
| `just install` | Install / sync all dependencies |
| `just run` | Analyze portfolio with default equal weights |
| `just run-weighted "0.1,0.2,..."` | Analyze with custom comma-separated weights |
| `just run-store` | Analyze and persist results to SQLite |
| `just run-compact` | Output compact (single-line) JSON |
| `just test` | Run all tests |
| `just test-coverage` | Run tests with coverage report |
| `just test-phase Solve` | Run tests for a specific phase |
| `just validate` | Verify type serialization roundtrip |
| `just ci` | Full sweep: validate + test + run |
| `just help` | Show CLI help |

## Nix

The project uses [uv2nix](https://github.com/pyproject-nix/uv2nix) for reproducible builds:

```bash
# Enter development shell (includes Python, uv, just, all deps)
nix develop

# Build the application as a Nix package
nix build
```

## Architecture

The tool is structured as a **typed 7-phase pipeline** where each phase has strongly-typed inputs (`Hom/`) and outputs (`Product/`):

```
Discovery -> Ingest -> Transform -> Solve -> Eval -> Project -> Compose
(validate)   (parse)   (normalize)  (compute) (check) (format)  (CLI)
```

### Types/ -- Production (what the system builds)

Code is organized into 7 layers, each with a distinct role:

| Layer | Directory | What lives here |
|-------|-----------|-----------------|
| **Identity** | `Types/Identity/` | Session metadata -- one canonical form with all defaults |
| **Inductive** | `Types/Inductive/` | Enumerations -- `MetricKind`, `OutputFormat`, `FillMethod`, etc. |
| **Dependent** | `Types/Dependent/` | Parameterized config -- bounded, validated fields like risk-free rate |
| **Hom** | `Types/Hom/{Phase}/` | Phase inputs -- one frozen Pydantic model per phase |
| **Product** | `Types/Product/{Phase}/` | Phase outputs -- `Output` + `Meta` pair per phase |
| **Monad** | `Types/Monad/` | Effect types -- errors, traces, metrics, alarms (structured side-effects) |
| **IO** | `Types/IO/IO{Phase}Phase/` | Phase executors -- the actual computation logic + JSON config |

### CoTypes/ -- Observation (tests that verify what was built)

Every layer in `Types/` has a corresponding dual in `CoTypes/` that tests it:

| Types/ Layer | CoTypes/ Dual | What it tests |
|-------------|---------------|---------------|
| `Identity/` | `CoIdentity/` | Defaults, immutability, serialization roundtrip |
| `Inductive/` | `CoInductive/` | Enum exhaustiveness, string roundtrip |
| `Dependent/` | `CoDependent/` | Bounds validation, constraint enforcement |
| `Hom/` | `CoHom/` | Input defaults, serialization roundtrip |
| `Product/` | `CoProduct/` | Output serialization roundtrip |
| `Monad/` | `Comonad/` | Effect type defaults, immutability |
| `IO/` | `CoIO/` | Phase executor tests, edge cases, integration |

This duality ensures that for every type the system defines, there is a corresponding test that observes its behavior.

### Testing

75 tests covering:

- **Edge cases**: weights summing > 1, zero returns, NaN metrics, missing columns
- **Boundary conditions**: single-asset portfolio, empty CSV, negative weights, insufficient data
- **Serialization**: roundtrip closure (`model_dump_json` -> `model_validate_json` == identity)
- **Integration**: full CLI pipeline end-to-end via typer test runner

## Dependencies

| Package | Role |
|---------|------|
| `pydantic` | Strongly-typed, frozen data models with validation |
| `returns` | Monadic error handling (`Result`, `Success`, `Failure`) |
| `sqlmodel` | Optional SQLite persistence |
| `typer` | CLI interface |
| `pandas` | CSV parsing and vectorized numeric operations |
| `pytest` | Test framework |

## License

MIT
