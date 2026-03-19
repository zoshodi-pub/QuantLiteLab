"""Types/Product/Eval/Output/default.py -- EvalOutput"""

from pydantic import BaseModel, ConfigDict


class ValidationCheck(BaseModel):
    """A single validation check result."""

    model_config = ConfigDict(frozen=True)

    q_eval_check_name: str = ""
    q_eval_check_passed: bool = False
    q_eval_check_message: str = ""


class EvalOutput(BaseModel):
    """Phase 5 output: validation results."""

    model_config = ConfigDict(frozen=True)

    q_eval_checks: list[ValidationCheck] = []
    q_eval_all_passed: bool = False
    q_eval_pass_count: int = 0
    q_eval_total_count: int = 0
