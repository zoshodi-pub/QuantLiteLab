"""CoTypes/CoIO/CoIOTransformPhase/default.py -- Tests for the Transform phase"""

import math

from returns.result import Failure, Success

from Types.Hom.Transform.default import TransformHom
from Types.IO.IOTransformPhase.default import run_transform
from Types.Inductive.default import FillMethod
from Types.Product.Ingest.Output.default import IngestOutput


def _make_ingest(
    returns: list[list[float]], n_assets: int, n_rows: int | None = None
) -> IngestOutput:
    actual_rows = n_rows if n_rows is not None else len(returns)
    return IngestOutput(
        q_ingest_dates=[f"2024-01-{i + 1:02d}" for i in range(actual_rows)],
        q_ingest_asset_names=[f"asset_{i + 1:02d}_return" for i in range(n_assets)],
        q_ingest_returns=returns,
        q_ingest_record_count=actual_rows,
        q_ingest_null_count=0,
    )


def test_transform_basic():
    """Transform succeeds with valid data."""
    returns = [[0.01, -0.005]] * 100
    ingest = _make_ingest(returns, 2)
    result = run_transform(TransformHom(), ingest)
    assert isinstance(result, Success)
    output, meta = result.unwrap()
    assert len(output.q_transform_mean_returns) == 2
    assert len(output.q_transform_std_returns) == 2
    assert output.q_transform_observation_count == 100


def test_transform_empty_returns():
    """Transform fails with empty returns."""
    ingest = _make_ingest([], 2, 0)
    result = run_transform(TransformHom(), ingest)
    assert isinstance(result, Failure)


def test_transform_single_row():
    """Transform fails with single row (need >= 2 for stats)."""
    ingest = _make_ingest([[0.01, -0.005]], 2, 1)
    result = run_transform(TransformHom(), ingest)
    assert isinstance(result, Failure)


def test_transform_fill_zero():
    """Transform fills NaN with zero."""
    returns = [[0.01, float("nan")], [0.02, 0.01]]
    ingest = _make_ingest(returns, 2)
    result = run_transform(
        TransformHom(q_transform_fill_method=FillMethod.zero), ingest
    )
    assert isinstance(result, Success)
    output, meta = result.unwrap()
    assert meta.ops_transform_fill_count == 1
    assert not any(
        math.isnan(v) for row in output.q_transform_clean_returns for v in row
    )


def test_transform_fill_forward():
    """Transform fills NaN with forward fill."""
    returns = [[0.01, 0.02], [float("nan"), 0.03], [0.04, float("nan")]]
    ingest = _make_ingest(returns, 2)
    result = run_transform(
        TransformHom(q_transform_fill_method=FillMethod.forward), ingest
    )
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    assert output.q_transform_clean_returns[1][0] == 0.01  # forward filled
    assert output.q_transform_clean_returns[2][1] == 0.03  # forward filled


def test_transform_no_assets():
    """Transform fails with zero assets."""
    ingest = IngestOutput()
    result = run_transform(TransformHom(), ingest)
    assert isinstance(result, Failure)
