"""CoTypes/CoIO/CoIOEvalPhase/default.py -- Phase 5 Observer

Coalgebraic observation of the Eval executor.
Comprehensive edge case testing for validation checks.
"""

from returns.result import Success

from Types.Hom.Eval.default import EvalHom
from Types.IO.IOEvalPhase.default import run_eval
from Types.Product.Solve.Output.default import SolveOutput


def _make_solve(
    variance: float = 0.001,
    sharpe: float = 0.5,
    drawdown: float = -0.05,
    mean_return: float = 0.0003,
    weights: list[float] | None = None,
) -> SolveOutput:
    """Helper: create SolveOutput with specific values."""
    w = weights or [0.5, 0.5]
    vol = (abs(variance) ** 0.5) if variance >= 0 else 0.0
    return SolveOutput(
        q_solve_portfolio_variance=variance,
        q_solve_portfolio_volatility=vol,
        q_solve_sharpe_ratio=sharpe,
        q_solve_max_drawdown=drawdown,
        q_solve_mean_return=mean_return,
        q_solve_weights_used=w,
        q_solve_asset_contributions=[0.5] * len(w),
    )


def test_eval_all_pass():
    """Eval passes with valid inputs."""
    solve = _make_solve()
    result = run_eval(EvalHom(), solve, observation_count=100)
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    assert output.q_eval_all_passed is True
    assert output.q_eval_pass_count == output.q_eval_total_count


def test_eval_weights_exceed_max():
    """Eval fails when weights sum > max_weight_sum."""
    solve = _make_solve(weights=[0.6, 0.6])
    result = run_eval(EvalHom(), solve, observation_count=100)
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    weight_check = next(
        c for c in output.q_eval_checks if c.q_eval_check_name == "weight_sum"
    )
    assert weight_check.q_eval_check_passed is False


def test_eval_negative_weights():
    """Eval fails when weights are negative (and not allowed)."""
    solve = _make_solve(weights=[0.8, -0.2])
    result = run_eval(EvalHom(), solve, observation_count=100)
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    neg_check = next(
        c for c in output.q_eval_checks if c.q_eval_check_name == "non_negative_weights"
    )
    assert neg_check.q_eval_check_passed is False


def test_eval_negative_weights_allowed():
    """Eval passes negative weights when allowed."""
    solve = _make_solve(weights=[0.8, -0.2])
    hom = EvalHom(q_eval_allow_negative_weights=True)
    result = run_eval(hom, solve, observation_count=100)
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    neg_check = next(
        c for c in output.q_eval_checks if c.q_eval_check_name == "non_negative_weights"
    )
    assert neg_check.q_eval_check_passed is True


def test_eval_nan_metrics():
    """Eval detects NaN in computed metrics."""
    solve = _make_solve(variance=float("nan"))
    result = run_eval(EvalHom(), solve, observation_count=100)
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    nan_check = next(
        c for c in output.q_eval_checks if c.q_eval_check_name == "no_nan_metrics"
    )
    assert nan_check.q_eval_check_passed is False


def test_eval_insufficient_observations():
    """Eval fails with too few observations."""
    solve = _make_solve()
    result = run_eval(EvalHom(q_eval_min_observations=50), solve, observation_count=5)
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    obs_check = next(
        c for c in output.q_eval_checks if c.q_eval_check_name == "min_observations"
    )
    assert obs_check.q_eval_check_passed is False


def test_eval_negative_variance():
    """Eval detects negative variance (mathematically impossible but defensive)."""
    solve = _make_solve(variance=-0.001)
    result = run_eval(EvalHom(), solve, observation_count=100)
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    var_check = next(
        c
        for c in output.q_eval_checks
        if c.q_eval_check_name == "variance_non_negative"
    )
    assert var_check.q_eval_check_passed is False


def test_eval_drawdown_out_of_bounds():
    """Eval detects drawdown outside [-1, 0]."""
    solve = _make_solve(drawdown=0.5)  # Positive drawdown is invalid
    result = run_eval(EvalHom(), solve, observation_count=100)
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    dd_check = next(
        c for c in output.q_eval_checks if c.q_eval_check_name == "drawdown_bounded"
    )
    assert dd_check.q_eval_check_passed is False


def test_eval_weight_tolerance():
    """Eval respects weight tolerance for floating point."""
    # Weights sum to 1.0000001 -- should pass with default tolerance
    solve = _make_solve(weights=[0.5, 0.5000001])
    result = run_eval(EvalHom(), solve, observation_count=100)
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    weight_check = next(
        c for c in output.q_eval_checks if c.q_eval_check_name == "weight_sum"
    )
    assert weight_check.q_eval_check_passed is True


def test_eval_check_count():
    """Eval runs exactly 6 checks."""
    solve = _make_solve()
    result = run_eval(EvalHom(), solve, observation_count=100)
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    assert output.q_eval_total_count == 6
