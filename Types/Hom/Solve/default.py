"""Types/Hom/Solve/default.py -- SolveHom

Profunctor domain for Phase 4: Solve.
Morphism input specification for risk metric computation.
"""

from pydantic import BaseModel, ConfigDict, Field

from Types.Inductive.default import MetricKind


class SolveHom(BaseModel):
    """Phase 4 input: weights and parameters for risk metric computation."""

    model_config = ConfigDict(frozen=True)

    q_solve_weights: list[float] = Field(
        default_factory=list,
        description="Portfolio weights per asset (empty = equal weight)",
    )
    q_solve_risk_free_rate: float = Field(
        default=0.04,
        ge=0.0,
        le=0.5,
        description="Annualized risk-free rate for Sharpe",
    )
    q_solve_trading_days: int = Field(
        default=252,
        ge=1,
        le=366,
        description="Trading days per year for annualization",
    )
    q_solve_metrics: list[MetricKind] = Field(
        default_factory=lambda: list(MetricKind),
        description="Which metrics to compute",
    )
