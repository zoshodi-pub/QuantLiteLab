"""Types/Product/Solve/Output/default.py -- SolveOutput"""

from pydantic import BaseModel, ConfigDict


class SolveOutput(BaseModel):
    """Phase 4 output: computed risk metrics."""

    model_config = ConfigDict(frozen=True)

    q_solve_portfolio_variance: float = 0.0
    q_solve_portfolio_volatility: float = 0.0
    q_solve_sharpe_ratio: float = 0.0
    q_solve_max_drawdown: float = 0.0
    q_solve_mean_return: float = 0.0
    q_solve_weights_used: list[float] = []
    q_solve_asset_contributions: list[float] = []
