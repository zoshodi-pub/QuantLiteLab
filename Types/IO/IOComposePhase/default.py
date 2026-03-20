"""Types/IO/IOComposePhase/default.py -- Phase 7: Compose Executor

CLI entry point and pipeline orchestrator.
Chains all 6 phases: Discovery -> Ingest -> Transform -> Solve -> Eval -> Project.
Uses typer for CLI and returns for monadic error handling.
"""

import sys
from typing import Optional

import typer
from returns.result import Failure

from Types.Hom.Compose.default import ComposeHom
from Types.Hom.Discovery.default import DiscoveryHom
from Types.Hom.Eval.default import EvalHom
from Types.Hom.Ingest.default import IngestHom
from Types.Hom.Project.default import ProjectHom
from Types.Hom.Solve.default import SolveHom
from Types.Hom.Transform.default import TransformHom
from Types.Identity.default import PortfolioIdentity
from Types.IO.IODiscoveryPhase.default import run_discovery
from Types.IO.IOEvalPhase.default import run_eval
from Types.IO.IOIngestPhase.default import run_ingest
from Types.IO.IOProjectPhase.default import run_project
from Types.IO.IOSolvePhase.default import run_solve
from Types.IO.IOTransformPhase.default import run_transform

app = typer.Typer(
    name="quantlite",
    help="Functional portfolio risk metric analysis tool",
    add_completion=False,
)


def _run_pipeline(hom: ComposeHom) -> None:
    """Execute the full 7-phase pipeline. Functional composition of all phase steps."""
    identity = PortfolioIdentity.create()

    # Phase 1: Discovery
    disc_result = run_discovery(hom.ops_compose_discovery)
    if isinstance(disc_result, Failure):
        typer.echo(f"Discovery failed: {disc_result.failure()}", err=True)
        raise typer.Exit(code=1)
    disc_output, _disc_meta = disc_result.unwrap()

    # Phase 2: Ingest
    ing_result = run_ingest(
        hom.ops_compose_ingest,
        disc_output,
        csv_path=hom.ops_compose_discovery.q_discovery_csv_path,
    )
    if isinstance(ing_result, Failure):
        typer.echo(f"Ingest failed: {ing_result.failure()}", err=True)
        raise typer.Exit(code=1)
    ing_output, _ing_meta = ing_result.unwrap()

    # Phase 3: Transform
    xfm_result = run_transform(hom.ops_compose_transform, ing_output)
    if isinstance(xfm_result, Failure):
        typer.echo(f"Transform failed: {xfm_result.failure()}", err=True)
        raise typer.Exit(code=1)
    xfm_output, _xfm_meta = xfm_result.unwrap()

    # Phase 4: Solve
    slv_result = run_solve(hom.ops_compose_solve, xfm_output)
    if isinstance(slv_result, Failure):
        typer.echo(f"Solve failed: {slv_result.failure()}", err=True)
        raise typer.Exit(code=1)
    slv_output, _slv_meta = slv_result.unwrap()

    # Phase 5: Eval
    evl_result = run_eval(
        hom.ops_compose_eval,
        slv_output,
        observation_count=xfm_output.q_transform_observation_count,
    )
    if isinstance(evl_result, Failure):
        typer.echo(f"Eval failed: {evl_result.failure()}", err=True)
        raise typer.Exit(code=1)
    evl_output, _evl_meta = evl_result.unwrap()

    # Phase 6: Project
    prj_result = run_project(
        hom.ops_compose_project,
        slv_output,
        evl_output,
        session_id=identity.ops_session_id,
    )
    if isinstance(prj_result, Failure):
        typer.echo(f"Project failed: {prj_result.failure()}", err=True)
        raise typer.Exit(code=1)
    prj_output, _prj_meta = prj_result.unwrap()

    # Output the result
    typer.echo(prj_output.ops_project_json_result)

    if not evl_output.q_eval_all_passed:
        typer.echo(
            f"\nWarning: {evl_output.q_eval_total_count - evl_output.q_eval_pass_count} "
            f"validation check(s) failed",
            err=True,
        )


@app.command()
def analyze(
    csv_path: str = typer.Argument(
        "data/sample_portfolio.csv",
        help="Path to portfolio returns CSV file",
    ),
    weights: Optional[str] = typer.Option(
        None,
        "--weights",
        "-w",
        help="Comma-separated asset weights (e.g., '0.1,0.2,0.3,...'). Default: equal weights.",
    ),
    risk_free_rate: float = typer.Option(
        0.04,
        "--risk-free-rate",
        "-r",
        help="Annualized risk-free rate for Sharpe ratio",
    ),
    trading_days: int = typer.Option(
        252,
        "--trading-days",
        "-t",
        help="Trading days per year for annualization",
    ),
    store: bool = typer.Option(
        False,
        "--store",
        "-s",
        help="Persist results to SQLite database",
    ),
    db_path: str = typer.Option(
        "quantlite_results.db",
        "--db-path",
        help="SQLite database path (used with --store)",
    ),
    pretty: bool = typer.Option(
        True,
        "--pretty/--compact",
        help="Pretty-print or compact JSON output",
    ),
) -> None:
    """Analyze portfolio risk metrics from a CSV of historical daily returns."""
    # Parse weights from comma-separated string
    parsed_weights: list[float] = []
    if weights:
        try:
            parsed_weights = [float(w.strip()) for w in weights.split(",")]
        except ValueError as e:
            typer.echo(f"Invalid weights format: {e}", err=True)
            raise typer.Exit(code=1)

    # Compose all sub-phase Homs
    hom = ComposeHom(
        ops_compose_discovery=DiscoveryHom(q_discovery_csv_path=csv_path),
        ops_compose_ingest=IngestHom(),
        ops_compose_transform=TransformHom(q_transform_trading_days=trading_days),
        ops_compose_solve=SolveHom(
            q_solve_weights=parsed_weights,
            q_solve_risk_free_rate=risk_free_rate,
            q_solve_trading_days=trading_days,
        ),
        ops_compose_eval=EvalHom(),
        ops_compose_project=ProjectHom(
            ops_project_store=store,
            ops_project_db_path=db_path,
            ops_project_pretty=pretty,
        ),
    )

    _run_pipeline(hom)


if __name__ == "__main__":
    app()
