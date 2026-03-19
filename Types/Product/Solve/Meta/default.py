"""Types/Product/Solve/Meta/default.py -- SolveMeta"""

from pydantic import BaseModel, ConfigDict


class SolveMeta(BaseModel):
    model_config = ConfigDict(frozen=True)

    ops_solve_timestamp: str = ""
    ops_solve_duration_ms: float = 0.0
    ops_solve_metrics_computed: int = 0
