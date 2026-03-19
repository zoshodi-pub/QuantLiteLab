"""Types/IO/IOIngestPhase/default.py -- Phase 2: Ingest Executor

Parses CSV into typed immutable records using pandas.
Functional: no mutation, all transformations return new structures.
"""

from datetime import datetime, timezone
import time

import pandas as pd
from returns.result import Result, Success, Failure

from Types.Hom.Ingest.default import IngestHom
from Types.Product.Discovery.Output.default import DiscoveryOutput
from Types.Product.Ingest.Meta.default import IngestMeta
from Types.Product.Ingest.Output.default import IngestOutput


def _parse_csv(
    csv_path: str,
    date_column: str,
    delimiter: str,
    asset_names: list[str],
) -> Result[tuple[list[str], list[list[float]], int], str]:
    """Parse CSV into dates and returns matrix. Pure functional transform."""
    try:
        df = pd.read_csv(csv_path, delimiter=delimiter)
    except Exception as e:
        return Failure(f"CSV parse error: {e}")

    if date_column not in df.columns:
        return Failure(f"Date column '{date_column}' not found")

    missing_assets = [a for a in asset_names if a not in df.columns]
    if missing_assets:
        return Failure(f"Missing asset columns: {missing_assets}")

    dates = df[date_column].astype(str).tolist()
    null_count = int(df[asset_names].isna().sum().sum())

    # Fill NaN with 0.0 (default fill method)
    returns_df = df[asset_names].fillna(0.0)
    returns = returns_df.values.tolist()

    return Success((dates, returns, null_count))


def run_ingest(
    hom: IngestHom,
    discovery: DiscoveryOutput,
    csv_path: str,
) -> Result[tuple[IngestOutput, IngestMeta], str]:
    """Execute Phase 2: Ingest.

    Profunctor arrow: IngestHom x DiscoveryOutput -> (IngestOutput, IngestMeta)
    """
    start = time.monotonic()

    parse_result = _parse_csv(
        csv_path=csv_path,
        date_column=hom.q_ingest_date_column,
        delimiter=hom.q_ingest_delimiter,
        asset_names=discovery.q_discovery_asset_names,
    )

    if isinstance(parse_result, Failure):
        return parse_result

    dates, returns, null_count = parse_result.unwrap()
    elapsed = (time.monotonic() - start) * 1000

    output = IngestOutput(
        q_ingest_dates=dates,
        q_ingest_asset_names=discovery.q_discovery_asset_names,
        q_ingest_returns=returns,
        q_ingest_record_count=len(dates),
        q_ingest_null_count=null_count,
    )
    meta = IngestMeta(
        ops_ingest_timestamp=datetime.now(timezone.utc).isoformat(),
        ops_ingest_duration_ms=round(elapsed, 2),
        ops_ingest_rows_parsed=len(dates),
    )
    return Success((output, meta))
