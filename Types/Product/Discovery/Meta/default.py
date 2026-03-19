"""Types/Product/Discovery/Meta/default.py -- DiscoveryMeta"""

from pydantic import BaseModel, ConfigDict


class DiscoveryMeta(BaseModel):
    """Phase 1 metadata: provenance of the discovery operation."""

    model_config = ConfigDict(frozen=True)

    ops_discovery_timestamp: str = ""
    ops_discovery_duration_ms: float = 0.0
    ops_discovery_csv_path: str = ""
