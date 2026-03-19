"""Types/IO/IOTransformPhase/default.py -- Phase 3: Transform Executor

Normalizes returns, computes rolling statistics, handles missing data.
All transformations are functional: map/reduce over immutable structures.
"""

from datetime import datetime, timezone
from functools import reduce
import math
import time

from returns.result import Result, Success, Failure

from Types.Hom.Transform.default import TransformHom
from Types.Inductive.default import FillMethod
from Types.Product.Ingest.Output.default import IngestOutput
from Types.Product.Transform.Meta.default import TransformMeta
from Types.Product.Transform.Output.default import TransformOutput


def _fill_missing(
    returns: list[list[float]], method: FillMethod
) -> tuple[list[list[float]], int]:
    """Apply fill method to missing values. Pure function."""
    fill_count = 0
    if method == FillMethod.zero:
        filled = [[0.0 if math.isnan(v) else v for v in row] for row in returns]
        fill_count = sum(1 for row in returns for v in row if math.isnan(v))
    elif method == FillMethod.forward:
        filled = []
        prev_row = [0.0] * (len(returns[0]) if returns else 0)
        for row in returns:
            new_row = [prev_row[i] if math.isnan(v) else v for i, v in enumerate(row)]
            fill_count += sum(1 for v in row if math.isnan(v))
            filled.append(new_row)
            prev_row = new_row
    elif method == FillMethod.drop:
        filled = [row for row in returns if not any(math.isnan(v) for v in row)]
        fill_count = len(returns) - len(filled)
    else:
        filled = returns
    return filled, fill_count


def _compute_column_stats(
    returns: list[list[float]], n_assets: int
) -> tuple[list[float], list[float]]:
    """Compute per-asset mean and std using functional reduce. No loops."""
    if not returns:
        return [], []

    n = len(returns)

    # Transpose: rows of assets -> columns of time series per asset
    # Using map + reduce for functional style
    sums = reduce(
        lambda acc, row: [a + v for a, v in zip(acc, row)],
        returns,
        [0.0] * n_assets,
    )
    means = [s / n for s in sums]

    sq_diffs = reduce(
        lambda acc, row: [a + (v - m) ** 2 for a, v, m in zip(acc, row, means)],
        returns,
        [0.0] * n_assets,
    )
    stds = [math.sqrt(s / max(n - 1, 1)) for s in sq_diffs]

    return means, stds


def run_transform(
    hom: TransformHom,
    ingest: IngestOutput,
) -> Result[tuple[TransformOutput, TransformMeta], str]:
    """Execute Phase 3: Transform.

    Profunctor arrow: TransformHom x IngestOutput -> (TransformOutput, TransformMeta)
    """
    start = time.monotonic()

    if not ingest.q_ingest_returns:
        return Failure("No return data to transform")

    n_assets = len(ingest.q_ingest_asset_names)
    if n_assets == 0:
        return Failure("No assets found in ingest output")

    clean_returns, fill_count = _fill_missing(
        ingest.q_ingest_returns, hom.q_transform_fill_method
    )

    if len(clean_returns) < 2:
        return Failure(
            f"Insufficient data after cleaning: {len(clean_returns)} rows (need >= 2)"
        )

    means, stds = _compute_column_stats(clean_returns, n_assets)

    elapsed = (time.monotonic() - start) * 1000
    output = TransformOutput(
        q_transform_asset_names=ingest.q_ingest_asset_names,
        q_transform_clean_returns=clean_returns,
        q_transform_mean_returns=means,
        q_transform_std_returns=stds,
        q_transform_observation_count=len(clean_returns),
    )
    meta = TransformMeta(
        ops_transform_timestamp=datetime.now(timezone.utc).isoformat(),
        ops_transform_duration_ms=round(elapsed, 2),
        ops_transform_fill_count=fill_count,
    )
    return Success((output, meta))
