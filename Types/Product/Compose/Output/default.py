"""Types/Product/Compose/Output/default.py -- ComposeOutput"""

from pydantic import BaseModel, ConfigDict

from Types.Product.Eval.Output.default import EvalOutput
from Types.Product.Solve.Output.default import SolveOutput


class ComposeOutput(BaseModel):
    """Phase 7 output: complete pipeline result."""

    model_config = ConfigDict(frozen=True)

    ops_compose_session_id: str = ""
    q_compose_solve_result: SolveOutput = SolveOutput()
    q_compose_eval_result: EvalOutput = EvalOutput()
    ops_compose_status: str = "success"
