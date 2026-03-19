"""Types/Product/Transform/Output/default.py -- TransformOutput"""

from pydantic import BaseModel, ConfigDict


class TransformOutput(BaseModel):
    """Phase 3 output: normalized returns and rolling statistics."""

    model_config = ConfigDict(frozen=True)

    q_transform_asset_names: list[str] = []
    q_transform_clean_returns: list[list[float]] = []
    q_transform_mean_returns: list[float] = []
    q_transform_std_returns: list[float] = []
    q_transform_observation_count: int = 0
