"""Types/Hom/Transform/default.py -- TransformHom

Profunctor domain for Phase 3: Transform.
Morphism input specification for return normalization and rolling statistics.
"""

from pydantic import BaseModel, ConfigDict, Field

from Types.Inductive.default import FillMethod


class TransformHom(BaseModel):
    """Phase 3 input: how to normalize and transform raw returns."""

    model_config = ConfigDict(frozen=True)

    q_transform_rolling_window: int = Field(
        default=20,
        ge=2,
        le=252,
        description="Window size for rolling statistics",
    )
    q_transform_fill_method: FillMethod = Field(
        default=FillMethod.zero,
        description="Strategy for missing values",
    )
    q_transform_annualize: bool = Field(
        default=True,
        description="Whether to annualize computed statistics",
    )
    q_transform_trading_days: int = Field(
        default=252,
        ge=1,
        le=366,
        description="Trading days per year for annualization",
    )
