"""Types/IO/IOProjectPhase/default.py -- Phase 6: Project Executor

Formats results as JSON and optionally persists to SQLite via SQLModel.
"""

import json
from datetime import datetime, timezone
from typing import Optional
import time

from returns.result import Result, Success, Failure
from sqlmodel import Field as SQLField
from sqlmodel import Session, SQLModel, create_engine

from Types.Hom.Project.default import ProjectHom
from Types.Inductive.default import OutputFormat
from Types.Product.Eval.Output.default import EvalOutput
from Types.Product.Project.Meta.default import ProjectMeta
from Types.Product.Project.Output.default import ProjectOutput
from Types.Product.Solve.Output.default import SolveOutput


class ResultRecord(SQLModel, table=True):
    """SQLModel table for persisted results."""

    id: Optional[int] = SQLField(default=None, primary_key=True)
    session_id: str
    result_json: str
    created_at: str


def _format_json(
    solve: SolveOutput,
    eval_result: EvalOutput,
    session_id: str,
    pretty: bool,
) -> str:
    """Format results as JSON string. Pure function."""
    result = {
        "session_id": session_id,
        "metrics": {
            "portfolio_variance": solve.q_solve_portfolio_variance,
            "portfolio_volatility": solve.q_solve_portfolio_volatility,
            "sharpe_ratio": solve.q_solve_sharpe_ratio,
            "max_drawdown": solve.q_solve_max_drawdown,
            "mean_return": solve.q_solve_mean_return,
        },
        "weights": solve.q_solve_weights_used,
        "asset_contributions": solve.q_solve_asset_contributions,
        "validation": {
            "all_passed": eval_result.q_eval_all_passed,
            "pass_count": eval_result.q_eval_pass_count,
            "total_count": eval_result.q_eval_total_count,
            "checks": [
                {
                    "name": c.q_eval_check_name,
                    "passed": c.q_eval_check_passed,
                    "message": c.q_eval_check_message,
                }
                for c in eval_result.q_eval_checks
            ],
        },
    }
    indent = 2 if pretty else None
    return json.dumps(result, indent=indent)


def _store_to_db(
    db_path: str,
    session_id: str,
    json_result: str,
) -> Result[int, str]:
    """Persist result to SQLite via SQLModel. Returns record ID."""
    try:
        engine = create_engine(f"sqlite:///{db_path}")
        SQLModel.metadata.create_all(engine)

        record = ResultRecord(
            session_id=session_id,
            result_json=json_result,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        with Session(engine) as session:
            session.add(record)
            session.commit()
            session.refresh(record)
            return Success(record.id or -1)
    except Exception as e:
        return Failure(f"DB write failed: {e}")


def run_project(
    hom: ProjectHom,
    solve: SolveOutput,
    eval_result: EvalOutput,
    session_id: str,
) -> Result[tuple[ProjectOutput, ProjectMeta], str]:
    """Execute Phase 6: Project.

    Profunctor arrow: ProjectHom x SolveOutput x EvalOutput -> (ProjectOutput, ProjectMeta)
    """
    start = time.monotonic()

    json_result = _format_json(solve, eval_result, session_id, hom.ops_project_pretty)

    stored = False
    record_id = -1

    if hom.ops_project_store:
        store_result = _store_to_db(hom.ops_project_db_path, session_id, json_result)
        if isinstance(store_result, Success):
            stored = True
            record_id = store_result.unwrap()
        elif isinstance(store_result, Failure):
            return store_result

    elapsed = (time.monotonic() - start) * 1000
    output = ProjectOutput(
        ops_project_json_result=json_result,
        ops_project_stored=stored,
        ops_project_db_record_id=record_id,
    )
    meta = ProjectMeta(
        ops_project_timestamp=datetime.now(timezone.utc).isoformat(),
        ops_project_duration_ms=round(elapsed, 2),
        ops_project_output_format=hom.ops_project_output_format.value,
    )
    return Success((output, meta))
