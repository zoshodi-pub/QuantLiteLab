"""Types/Product/Ingest/Meta/default.py -- IngestMeta"""

from pydantic import BaseModel, ConfigDict


class IngestMeta(BaseModel):
    model_config = ConfigDict(frozen=True)

    ops_ingest_timestamp: str = ""
    ops_ingest_duration_ms: float = 0.0
    ops_ingest_rows_parsed: int = 0
