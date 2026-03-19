"""Types/Product/Discovery/Output/default.py -- DiscoveryOutput"""

from pydantic import BaseModel, ConfigDict


class DiscoveryOutput(BaseModel):
    """Phase 1 output: what was discovered about the CSV source."""

    model_config = ConfigDict(frozen=True)

    q_discovery_asset_names: list[str] = []
    q_discovery_row_count: int = 0
    q_discovery_date_start: str = ""
    q_discovery_date_end: str = ""
    q_discovery_column_count: int = 0
