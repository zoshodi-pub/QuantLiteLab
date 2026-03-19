"""Types/Product/Eval/Meta/default.py -- EvalMeta"""

from pydantic import BaseModel, ConfigDict


class EvalMeta(BaseModel):
    model_config = ConfigDict(frozen=True)

    ops_eval_timestamp: str = ""
    ops_eval_duration_ms: float = 0.0
    ops_eval_checks_run: int = 0
