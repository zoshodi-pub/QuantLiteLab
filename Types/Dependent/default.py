"""Types/Dependent/default.py -- Stratum 3: Indexed / Fibered Structures (Liquid Crystal)

Parameterized structures indexed over Inductive types.
Partial symmetry -- degrees of freedom are continuous but constrained.
All fields have defaults. Frozen (immutable).
"""

from pydantic import BaseModel, ConfigDict, Field

from Types.Inductive.default import FillMethod


class RiskDependent(BaseModel):
    """Risk computation parameters.

    Indexed over MetricKind implicitly -- the risk-free rate and
    trading_days parameterize Sharpe and annualization calculations.
    """

    model_config = ConfigDict(frozen=True)

    q_risk_free_rate: float = Field(
        default=0.04,
        ge=0.0,
        le=0.5,
        description="Annualized risk-free rate for Sharpe ratio computation",
    )
    q_trading_days: int = Field(
        default=252,
        ge=1,
        le=366,
        description="Trading days per year for annualization",
    )
    q_rolling_window: int = Field(
        default=20,
        ge=2,
        le=252,
        description="Window size for rolling statistics",
    )
    q_fill_method: FillMethod = Field(
        default=FillMethod.zero,
        description="Strategy for handling missing return values",
    )
    q_weight_tolerance: float = Field(
        default=1e-6,
        ge=0.0,
        le=0.01,
        description="Numerical tolerance for weight sum validation",
    )
    q_min_observations: int = Field(
        default=10,
        ge=2,
        le=500,
        description="Minimum data points required for metric computation",
    )
