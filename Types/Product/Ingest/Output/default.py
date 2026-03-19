"""Types/Product/Ingest/Output/default.py -- IngestOutput"""

from pydantic import BaseModel, ConfigDict


class IngestOutput(BaseModel):
    """Phase 2 output: parsed and typed return records."""

    model_config = ConfigDict(frozen=True)

    q_ingest_dates: list[str] = []
    q_ingest_asset_names: list[str] = []
    q_ingest_returns: list[list[float]] = []
    q_ingest_record_count: int = 0
    q_ingest_null_count: int = 0
