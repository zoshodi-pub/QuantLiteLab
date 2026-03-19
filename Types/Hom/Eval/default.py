"""Types/Hom/Eval/default.py -- EvalHom

Profunctor domain for Phase 5: Eval.
Morphism input specification for validation and edge case checking.
"""

from pydantic import BaseModel, ConfigDict, Field


class EvalHom(BaseModel):
    """Phase 5 input: validation parameters for weight and metric checks."""

    model_config = ConfigDict(frozen=True)

    q_eval_weight_tolerance: float = Field(
        default=1e-6,
        ge=0.0,
        le=0.01,
        description="Numerical tolerance for weight sum check",
    )
    q_eval_max_weight_sum: float = Field(
        default=1.0,
        ge=0.0,
        le=10.0,
        description="Maximum allowed sum of weights",
    )
    q_eval_allow_negative_weights: bool = Field(
        default=False,
        description="Whether to allow short positions (negative weights)",
    )
    q_eval_min_observations: int = Field(
        default=10,
        ge=2,
        le=500,
        description="Minimum observations for valid metric computation",
    )
