"""CoTypes/CoIO/CoIOSolvePhase/default.py -- Phase 4 Observer

Coalgebraic observation of the Solve executor.
Comprehensive edge cases for risk metric computation.
"""

import math

from returns.result import Failure, Success

from Types.Hom.Solve.default import SolveHom
from Types.IO.IOSolvePhase.default import (
    _covariance_matrix,
    _equal_weights,
    _max_drawdown,
    _portfolio_return,
    _portfolio_variance,
    _sharpe_ratio,
    run_solve,
)
from Types.Product.Transform.Output.default import TransformOutput


def _make_transform(returns: list[list[float]], n_assets: int) -> TransformOutput:
    """Helper: create TransformOutput from raw returns."""
    asset_names = [f"asset_{i + 1:02d}_return" for i in range(n_assets)]
    n = len(returns)
    means = (
        [sum(r[i] for r in returns) / n for i in range(n_assets)]
        if n > 0
        else [0.0] * n_assets
    )
    stds = [0.01] * n_assets
    return TransformOutput(
        q_transform_asset_names=asset_names,
        q_transform_clean_returns=returns,
        q_transform_mean_returns=means,
        q_transform_std_returns=stds,
        q_transform_observation_count=n,
    )


def test_equal_weights():
    """Equal weights sum to 1.0."""
    w = _equal_weights(20)
    assert len(w) == 20
    assert abs(sum(w) - 1.0) < 1e-10


def test_equal_weights_zero():
    """Zero assets returns empty weights."""
    assert _equal_weights(0) == []


def test_solve_with_equal_weights():
    """Solve succeeds with default (equal) weights."""
    returns = [[0.01, -0.005, 0.002]] * 100
    xfm = _make_transform(returns, 3)
    hom = SolveHom()
    result = run_solve(hom, xfm)
    assert isinstance(result, Success)
    output, meta = result.unwrap()
    assert len(output.q_solve_weights_used) == 3
    assert not math.isnan(output.q_solve_portfolio_variance)
    assert not math.isnan(output.q_solve_sharpe_ratio)
    assert not math.isnan(output.q_solve_max_drawdown)


def test_solve_with_custom_weights():
    """Solve uses provided weights."""
    returns = [[0.01, -0.005]] * 50
    xfm = _make_transform(returns, 2)
    hom = SolveHom(q_solve_weights=[0.7, 0.3])
    result = run_solve(hom, xfm)
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    assert output.q_solve_weights_used == [0.7, 0.3]


def test_solve_weight_count_mismatch():
    """Solve fails when weight count != asset count."""
    returns = [[0.01, -0.005]] * 50
    xfm = _make_transform(returns, 2)
    hom = SolveHom(q_solve_weights=[0.5, 0.3, 0.2])
    result = run_solve(hom, xfm)
    assert isinstance(result, Failure)
    assert "count" in result.failure().lower()


def test_solve_zero_returns():
    """Solve handles all-zero returns (zero variance, zero Sharpe)."""
    returns = [[0.0, 0.0, 0.0]] * 100
    xfm = _make_transform(returns, 3)
    hom = SolveHom()
    result = run_solve(hom, xfm)
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    assert output.q_solve_portfolio_variance == 0.0
    assert output.q_solve_sharpe_ratio == 0.0
    assert output.q_solve_max_drawdown == 0.0


def test_solve_single_asset():
    """Solve works with a single asset."""
    returns = [[0.01]] * 100
    xfm = _make_transform(returns, 1)
    hom = SolveHom(q_solve_weights=[1.0])
    result = run_solve(hom, xfm)
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    assert output.q_solve_portfolio_variance == 0.0  # constant returns -> zero var
    assert len(output.q_solve_asset_contributions) == 1


def test_solve_no_assets():
    """Solve fails with zero assets."""
    xfm = TransformOutput()
    hom = SolveHom()
    result = run_solve(hom, xfm)
    assert isinstance(result, Failure)


def test_portfolio_variance_positive_semidefinite():
    """Portfolio variance is always >= 0 for any valid weights."""
    returns = [[0.01, -0.02, 0.015], [-0.005, 0.01, -0.003]] * 50
    means = [0.0025, -0.005, 0.006]
    cov = _covariance_matrix(returns, means, 3)
    for w in [[0.5, 0.3, 0.2], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]]:
        assert _portfolio_variance(w, cov) >= 0.0


def test_max_drawdown_bounded():
    """Max drawdown is always in [-1, 0]."""
    returns = [[0.05, -0.1], [-0.05, 0.08]] * 50
    dd = _max_drawdown(returns, [0.5, 0.5])
    assert -1.0 <= dd <= 0.0


def test_max_drawdown_no_loss():
    """Max drawdown is 0 when all returns are positive."""
    returns = [[0.01, 0.02]] * 50
    dd = _max_drawdown(returns, [0.5, 0.5])
    assert dd == 0.0


def test_sharpe_zero_volatility():
    """Sharpe is 0 when volatility is 0."""
    assert _sharpe_ratio(0.05, 0.0, 0.04, 252) == 0.0
