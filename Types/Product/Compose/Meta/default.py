"""Types/Product/Compose/Meta/default.py -- ComposeMeta"""

from pydantic import BaseModel, ConfigDict


class ComposeMeta(BaseModel):
    model_config = ConfigDict(frozen=True)

    ops_compose_timestamp: str = ""
    ops_compose_duration_ms: float = 0.0
    ops_compose_phases_completed: int = 0
