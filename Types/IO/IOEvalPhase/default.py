"""Types/IO/IOEvalPhase/default.py -- Phase 5: Eval Executor

Validates weights and metrics, checks edge cases.
All checks are pure functions returning immutable validation results.
"""

from datetime import datetime, timezone
import math
import time

from returns.result import Result, Success

from Types.Hom.Eval.default import EvalHom
from Types.Product.Eval.Meta.default import EvalMeta
from Types.Product.Eval.Output.default import EvalOutput, ValidationCheck
from Types.Product.Solve.Output.default import SolveOutput


def _check_weight_sum(
    weights: list[float], max_sum: float, tolerance: float
) -> ValidationCheck:
    """Check that weights sum to <= max_sum (within tolerance)."""
    weight_sum = sum(weights)
    passed = weight_sum <= max_sum + tolerance
    return ValidationCheck(
        q_eval_check_name="weight_sum",
        q_eval_check_passed=passed,
        q_eval_check_message=(
            f"Weight sum {weight_sum:.6f} <= {max_sum} (tol={tolerance})"
            if passed
            else f"Weight sum {weight_sum:.6f} exceeds max {max_sum} (tol={tolerance})"
        ),
    )


def _check_non_negative_weights(
    weights: list[float], allow_negative: bool
) -> ValidationCheck:
    """Check that all weights are non-negative (unless shorts allowed)."""
    if allow_negative:
        return ValidationCheck(
            q_eval_check_name="non_negative_weights",
            q_eval_check_passed=True,
            q_eval_check_message="Negative weights allowed (short positions enabled)",
        )
    negatives = [(i, w) for i, w in enumerate(weights) if w < 0]
    passed = len(negatives) == 0
    return ValidationCheck(
        q_eval_check_name="non_negative_weights",
        q_eval_check_passed=passed,
        q_eval_check_message=(
            "All weights non-negative"
            if passed
            else f"Negative weights at indices: {[i for i, _ in negatives]}"
        ),
    )


def _check_no_nan_metrics(solve: SolveOutput) -> ValidationCheck:
    """Check that no computed metrics are NaN."""
    nan_fields = []
    if math.isnan(solve.q_solve_portfolio_variance):
        nan_fields.append("variance")
    if math.isnan(solve.q_solve_sharpe_ratio):
        nan_fields.append("sharpe")
    if math.isnan(solve.q_solve_max_drawdown):
        nan_fields.append("max_drawdown")
    if math.isnan(solve.q_solve_mean_return):
        nan_fields.append("mean_return")
    passed = len(nan_fields) == 0
    return ValidationCheck(
        q_eval_check_name="no_nan_metrics",
        q_eval_check_passed=passed,
        q_eval_check_message=(
            "All metrics are finite" if passed else f"NaN found in: {nan_fields}"
        ),
    )


def _check_variance_non_negative(solve: SolveOutput) -> ValidationCheck:
    """Check that portfolio variance is non-negative."""
    passed = solve.q_solve_portfolio_variance >= 0.0
    return ValidationCheck(
        q_eval_check_name="variance_non_negative",
        q_eval_check_passed=passed,
        q_eval_check_message=(
            f"Variance {solve.q_solve_portfolio_variance:.10f} >= 0"
            if passed
            else f"Negative variance: {solve.q_solve_portfolio_variance}"
        ),
    )


def _check_drawdown_bounded(solve: SolveOutput) -> ValidationCheck:
    """Check that max drawdown is in [-1, 0] range."""
    dd = solve.q_solve_max_drawdown
    passed = -1.0 <= dd <= 0.0
    return ValidationCheck(
        q_eval_check_name="drawdown_bounded",
        q_eval_check_passed=passed,
        q_eval_check_message=(
            f"Max drawdown {dd:.6f} in [-1, 0]"
            if passed
            else f"Max drawdown {dd:.6f} out of bounds [-1, 0]"
        ),
    )


def _check_min_observations(
    observation_count: int, min_required: int
) -> ValidationCheck:
    """Check minimum observation count for statistical validity."""
    passed = observation_count >= min_required
    return ValidationCheck(
        q_eval_check_name="min_observations",
        q_eval_check_passed=passed,
        q_eval_check_message=(
            f"Observations {observation_count} >= {min_required}"
            if passed
            else f"Insufficient observations: {observation_count} < {min_required}"
        ),
    )


def run_eval(
    hom: EvalHom,
    solve: SolveOutput,
    observation_count: int,
) -> Result[tuple[EvalOutput, EvalMeta], str]:
    """Execute the Eval phase.

    (EvalHom, SolveOutput, observation_count) -> (EvalOutput, EvalMeta)
    """
    start = time.monotonic()

    # Apply all validation checks (functional: map over check functions)
    checks = [
        _check_weight_sum(
            solve.q_solve_weights_used,
            hom.q_eval_max_weight_sum,
            hom.q_eval_weight_tolerance,
        ),
        _check_non_negative_weights(
            solve.q_solve_weights_used, hom.q_eval_allow_negative_weights
        ),
        _check_no_nan_metrics(solve),
        _check_variance_non_negative(solve),
        _check_drawdown_bounded(solve),
        _check_min_observations(observation_count, hom.q_eval_min_observations),
    ]

    pass_count = sum(1 for c in checks if c.q_eval_check_passed)
    all_passed = pass_count == len(checks)

    elapsed = (time.monotonic() - start) * 1000
    output = EvalOutput(
        q_eval_checks=checks,
        q_eval_all_passed=all_passed,
        q_eval_pass_count=pass_count,
        q_eval_total_count=len(checks),
    )
    meta = EvalMeta(
        ops_eval_timestamp=datetime.now(timezone.utc).isoformat(),
        ops_eval_duration_ms=round(elapsed, 2),
        ops_eval_checks_run=len(checks),
    )
    return Success((output, meta))
