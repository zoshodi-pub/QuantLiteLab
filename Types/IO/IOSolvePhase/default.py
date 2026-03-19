"""Types/IO/IOSolvePhase/default.py -- Phase 4: Solve Executor

Computes portfolio variance, Sharpe ratio, max drawdown via pure functional
transformations. Uses map/reduce, no imperative loops.
"""

from datetime import datetime, timezone
from functools import reduce
import math
import time

from returns.result import Result, Success, Failure

from Types.Hom.Solve.default import SolveHom
from Types.Product.Solve.Meta.default import SolveMeta
from Types.Product.Solve.Output.default import SolveOutput
from Types.Product.Transform.Output.default import TransformOutput


def _equal_weights(n: int) -> list[float]:
    """Generate equal weights for n assets."""
    return [1.0 / n] * n if n > 0 else []


def _covariance_matrix(
    returns: list[list[float]], means: list[float], n_assets: int
) -> list[list[float]]:
    """Compute covariance matrix via functional reduce. No loops."""
    n = len(returns)
    if n < 2:
        return [[0.0] * n_assets for _ in range(n_assets)]

    # Initialize zero matrix
    zero_mat = [[0.0] * n_assets for _ in range(n_assets)]

    def accumulate_outer(acc: list[list[float]], row: list[float]) -> list[list[float]]:
        """Accumulate outer product of demeaned returns."""
        demeaned = [v - m for v, m in zip(row, means)]
        return [
            [acc[i][j] + demeaned[i] * demeaned[j] for j in range(n_assets)]
            for i in range(n_assets)
        ]

    cov_sum = reduce(accumulate_outer, returns, zero_mat)
    divisor = max(n - 1, 1)
    return [[cov_sum[i][j] / divisor for j in range(n_assets)] for i in range(n_assets)]


def _portfolio_variance(weights: list[float], cov_matrix: list[list[float]]) -> float:
    """Compute w^T * Cov * w using map/reduce."""
    # Cov * w
    cov_w = [
        reduce(lambda acc, jw: acc + jw[0] * jw[1], zip(row, weights), 0.0)
        for row in cov_matrix
    ]
    # w^T * (Cov * w)
    return reduce(lambda acc, iw: acc + iw[0] * iw[1], zip(weights, cov_w), 0.0)


def _portfolio_return(weights: list[float], means: list[float]) -> float:
    """Compute weighted mean return."""
    return reduce(lambda acc, wm: acc + wm[0] * wm[1], zip(weights, means), 0.0)


def _sharpe_ratio(
    port_return: float,
    port_volatility: float,
    risk_free_rate: float,
    trading_days: int,
) -> float:
    """Compute annualized Sharpe ratio."""
    annual_return = port_return * trading_days
    annual_vol = port_volatility * math.sqrt(trading_days)
    if annual_vol == 0.0:
        return 0.0
    return (annual_return - risk_free_rate) / annual_vol


def _max_drawdown(returns: list[list[float]], weights: list[float]) -> float:
    """Compute max drawdown from portfolio returns series.

    Uses functional accumulation: scan over cumulative returns,
    track running max, compute drawdown at each point.
    """
    # Compute weighted portfolio returns per period
    port_returns = [
        reduce(lambda acc, wv: acc + wv[0] * wv[1], zip(weights, row), 0.0)
        for row in returns
    ]

    if not port_returns:
        return 0.0

    # Cumulative wealth: scan (functional fold keeping intermediates)
    def _scan_wealth(acc: list[float], r: float) -> list[float]:
        prev = acc[-1] if acc else 1.0
        return [*acc, prev * (1.0 + r)]

    wealth = reduce(_scan_wealth, port_returns, [1.0])

    # Running max and drawdown via fold
    def _fold_drawdown(acc: tuple[float, float], w: float) -> tuple[float, float]:
        peak, max_dd = acc
        new_peak = max(peak, w)
        dd = (w - new_peak) / new_peak if new_peak != 0 else 0.0
        return (new_peak, min(max_dd, dd))

    _, max_dd = reduce(_fold_drawdown, wealth, (wealth[0], 0.0))
    return max_dd


def _asset_contributions(
    weights: list[float], cov_matrix: list[list[float]], port_variance: float
) -> list[float]:
    """Compute marginal risk contribution per asset."""
    if port_variance == 0.0:
        return [0.0] * len(weights)
    cov_w = [
        reduce(lambda acc, jw: acc + jw[0] * jw[1], zip(row, weights), 0.0)
        for row in cov_matrix
    ]
    return [w * cw / port_variance for w, cw in zip(weights, cov_w)]


def run_solve(
    hom: SolveHom,
    transform: TransformOutput,
) -> Result[tuple[SolveOutput, SolveMeta], str]:
    """Execute Phase 4: Solve.

    Profunctor arrow: SolveHom x TransformOutput -> (SolveOutput, SolveMeta)
    """
    start = time.monotonic()

    n_assets = len(transform.q_transform_asset_names)
    if n_assets == 0:
        return Failure("No assets in transform output")

    weights = hom.q_solve_weights if hom.q_solve_weights else _equal_weights(n_assets)

    if len(weights) != n_assets:
        return Failure(f"Weight count ({len(weights)}) != asset count ({n_assets})")

    cov_matrix = _covariance_matrix(
        transform.q_transform_clean_returns,
        transform.q_transform_mean_returns,
        n_assets,
    )

    port_var = _portfolio_variance(weights, cov_matrix)
    port_vol = math.sqrt(max(port_var, 0.0))
    port_ret = _portfolio_return(weights, transform.q_transform_mean_returns)
    sharpe = _sharpe_ratio(
        port_ret, port_vol, hom.q_solve_risk_free_rate, hom.q_solve_trading_days
    )
    max_dd = _max_drawdown(transform.q_transform_clean_returns, weights)
    contributions = _asset_contributions(weights, cov_matrix, port_var)

    elapsed = (time.monotonic() - start) * 1000
    output = SolveOutput(
        q_solve_portfolio_variance=round(port_var, 10),
        q_solve_portfolio_volatility=round(port_vol, 10),
        q_solve_sharpe_ratio=round(sharpe, 6),
        q_solve_max_drawdown=round(max_dd, 6),
        q_solve_mean_return=round(port_ret, 10),
        q_solve_weights_used=weights,
        q_solve_asset_contributions=[round(c, 6) for c in contributions],
    )
    meta = SolveMeta(
        ops_solve_timestamp=datetime.now(timezone.utc).isoformat(),
        ops_solve_duration_ms=round(elapsed, 2),
        ops_solve_metrics_computed=6,
    )
    return Success((output, meta))
