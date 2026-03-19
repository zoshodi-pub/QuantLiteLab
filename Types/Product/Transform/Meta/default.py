"""Types/Product/Transform/Meta/default.py -- TransformMeta"""

from pydantic import BaseModel, ConfigDict


class TransformMeta(BaseModel):
    model_config = ConfigDict(frozen=True)

    ops_transform_timestamp: str = ""
    ops_transform_duration_ms: float = 0.0
    ops_transform_fill_count: int = 0
