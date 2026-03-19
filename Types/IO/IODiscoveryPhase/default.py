"""Types/IO/IODiscoveryPhase/default.py -- Phase 1: Discovery Executor

Validates CSV path exists, sniffs schema, produces canonical asset list.
Pure functions for validation; returns-wrapped IO for file access.
"""

from datetime import datetime, timezone
from pathlib import Path
import time

from returns.result import Result, Success, Failure

from Types.Hom.Discovery.default import DiscoveryHom
from Types.Product.Discovery.Meta.default import DiscoveryMeta
from Types.Product.Discovery.Output.default import DiscoveryOutput


def _validate_csv_path(csv_path: str) -> Result[Path, str]:
    """Pure validation: does the path exist and is it a CSV?"""
    p = Path(csv_path)
    if not p.exists():
        return Failure(f"CSV file not found: {csv_path}")
    if not p.suffix.lower() == ".csv":
        return Failure(f"Expected .csv file, got: {p.suffix}")
    return Success(p)


def _sniff_schema(
    path: Path, delimiter: str, date_column: str
) -> Result[DiscoveryOutput, str]:
    """Read first and last rows to discover schema without full parse."""
    import pandas as pd

    try:
        df = pd.read_csv(path, delimiter=delimiter, nrows=0)
    except Exception as e:
        return Failure(f"Failed to read CSV header: {e}")

    columns = list(df.columns)
    if date_column not in columns:
        return Failure(f"Date column '{date_column}' not found. Columns: {columns}")

    asset_columns = [c for c in columns if c != date_column]
    if not asset_columns:
        return Failure("No asset return columns found (only date column present)")

    # Read full file for date range and row count
    try:
        df_full = pd.read_csv(path, delimiter=delimiter, usecols=[date_column])
    except Exception as e:
        return Failure(f"Failed to read date column: {e}")

    dates = df_full[date_column].dropna()
    return Success(
        DiscoveryOutput(
            q_discovery_asset_names=asset_columns,
            q_discovery_row_count=len(dates),
            q_discovery_date_start=str(dates.iloc[0]) if len(dates) > 0 else "",
            q_discovery_date_end=str(dates.iloc[-1]) if len(dates) > 0 else "",
            q_discovery_column_count=len(columns),
        )
    )


def run_discovery(
    hom: DiscoveryHom,
) -> Result[tuple[DiscoveryOutput, DiscoveryMeta], str]:
    """Execute Phase 1: Discovery.

    Profunctor arrow: DiscoveryHom -> (DiscoveryOutput, DiscoveryMeta)
    """
    start = time.monotonic()

    path_result = _validate_csv_path(hom.q_discovery_csv_path)
    if isinstance(path_result, Failure):
        return path_result

    schema_result = _sniff_schema(
        path_result.unwrap(),
        hom.q_discovery_delimiter,
        hom.q_discovery_date_column,
    )
    if isinstance(schema_result, Failure):
        return schema_result

    elapsed = (time.monotonic() - start) * 1000
    meta = DiscoveryMeta(
        ops_discovery_timestamp=datetime.now(timezone.utc).isoformat(),
        ops_discovery_duration_ms=round(elapsed, 2),
        ops_discovery_csv_path=hom.q_discovery_csv_path,
    )
    return Success((schema_result.unwrap(), meta))
