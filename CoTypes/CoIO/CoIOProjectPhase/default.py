"""CoTypes/CoIO/CoIOProjectPhase/default.py -- Tests for the Project phase"""

import json

from returns.result import Success

from Types.Hom.Project.default import ProjectHom
from Types.IO.IOProjectPhase.default import run_project
from Types.Product.Eval.Output.default import EvalOutput, ValidationCheck
from Types.Product.Solve.Output.default import SolveOutput


def _make_solve_eval():
    solve = SolveOutput(
        q_solve_portfolio_variance=0.001,
        q_solve_portfolio_volatility=0.0316,
        q_solve_sharpe_ratio=0.5,
        q_solve_max_drawdown=-0.05,
        q_solve_mean_return=0.0003,
        q_solve_weights_used=[0.5, 0.5],
        q_solve_asset_contributions=[0.5, 0.5],
    )
    eval_result = EvalOutput(
        q_eval_checks=[
            ValidationCheck(
                q_eval_check_name="test",
                q_eval_check_passed=True,
                q_eval_check_message="ok",
            ),
        ],
        q_eval_all_passed=True,
        q_eval_pass_count=1,
        q_eval_total_count=1,
    )
    return solve, eval_result


def test_project_json_output():
    """Project produces valid JSON."""
    solve, eval_result = _make_solve_eval()
    result = run_project(ProjectHom(), solve, eval_result, session_id="test123")
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    parsed = json.loads(output.ops_project_json_result)
    assert parsed["session_id"] == "test123"
    assert "metrics" in parsed
    assert "validation" in parsed


def test_project_store_to_db(tmp_path):
    """Project persists to SQLite when store=True."""
    solve, eval_result = _make_solve_eval()
    db = tmp_path / "test.db"
    hom = ProjectHom(ops_project_store=True, ops_project_db_path=str(db))
    result = run_project(hom, solve, eval_result, session_id="test456")
    assert isinstance(result, Success)
    output, _ = result.unwrap()
    assert output.ops_project_stored is True
    assert output.ops_project_db_record_id >= 0
    assert db.exists()
