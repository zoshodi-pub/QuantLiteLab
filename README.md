# QuantLiteLab

A functional, strongly-typed command-line tool for portfolio risk metric analysis.

## Overview

QuantLiteLab analyzes a portfolio of assets for basic risk metrics using functional programming principles. Given a CSV of historical daily returns for fictional assets, it computes portfolio variance, Sharpe ratio, and max drawdown -- outputting results in JSON format.

## Problem Statement

Build a command-line tool in Python that:

1. **Reads CSV input** -- a sample file with historical daily returns for 20 fictional assets over ~2 years (columns: `date`, `asset_01_return`, `asset_02_return`, ..., `asset_20_return`).
2. **Computes risk metrics** -- portfolio variance, Sharpe ratio, and max drawdown using functional transformations (immutable data structures, pure functions for calculations, higher-order functions like map/reduce for aggregations).
3. **Accepts user input** -- asset weights via command-line arguments.
4. **Outputs JSON** -- structured results with all computed metrics.
5. **Optionally persists** -- results to SQLite via `--store` flag.

## Functional Programming Principles

- **Immutability**: All core data structures are frozen (Pydantic `frozen=True`). No side effects in computation functions.
- **Composability**: Pipeline chains pure functions: `discover -> ingest -> transform -> solve -> eval -> project -> compose`.
- **No loops**: Aggregations use `map`, `reduce`, list comprehensions, and pandas vectorized operations instead of imperative loops.
- **Monadic error handling**: `dry-python/returns` (`IOResult`, `@safe`) for typed effect management.

## Architecture

The project follows a 7-phase profunctor pipeline where each phase has typed inputs (Hom) and outputs (Product):

```
Discovery -> Ingest -> Transform -> Solve -> Eval -> Project -> Compose
(validate)   (parse)   (normalize)  (compute) (check) (format)  (orchestrate)
```

### Type System (Pydantic)

- **Identity** (Stratum 1): Frozen canonical forms (`PortfolioIdentity`)
- **Inductive** (Stratum 2): Finite enumerations (`MetricKind`, `OutputFormat`, `FillMethod`)
- **Dependent** (Stratum 3): Parameterized structures (`RiskDependent`)
- **Hom** (Stratum 4): Phase input specifications (one per phase)
- **Product** (Stratum 5): Phase outputs (`Output` + `Meta` per phase)
- **Monad** (Stratum 6): Effect types (`ErrorMonad`, `TraceMonad`, etc.)
- **IO** (Stratum 7): Phase executors with JSON boundary

### Testing

Comprehensive test suite using `pytest`, covering:

- **Edge cases**: invalid weights summing > 1, zero returns, missing data columns
- **Boundary conditions**: single-asset portfolio, empty CSV, negative weights
- **Roundtrip closure**: serialization/deserialization integrity
- **Integration**: full pipeline end-to-end

## Quick Start

```bash
# Install dependencies
uv sync

# Run with equal weights (default)
uv run quantlite data/sample_portfolio.csv

# Run with custom weights
uv run quantlite data/sample_portfolio.csv --weights 0.1,0.05,0.05,0.1,0.05,0.05,0.1,0.05,0.05,0.1,0.05,0.05,0.05,0.03,0.03,0.02,0.02,0.02,0.02,0.01

# Run with optional SQLite persistence
uv run quantlite data/sample_portfolio.csv --store

# Run tests
uv run pytest
```

## Dependencies

| Package | Role |
|---------|------|
| `pydantic` | Strongly-typed data models (frozen, validated) |
| `returns` | Monadic error handling (`IOResult`, `@safe`) |
| `sqlmodel` | Optional SQLite persistence |
| `typer` | CLI interface |
| `pandas` | CSV parsing and vectorized computations |
| `pytest` | Test framework |

## License

MIT
