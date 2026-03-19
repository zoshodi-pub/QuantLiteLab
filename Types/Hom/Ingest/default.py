"""Types/Hom/Ingest/default.py -- IngestHom

Profunctor domain for Phase 2: Ingest.
Morphism input specification for CSV parsing into typed records.
"""

from pydantic import BaseModel, ConfigDict, Field


class IngestHom(BaseModel):
    """Phase 2 input: how to parse the discovered CSV into typed records."""

    model_config = ConfigDict(frozen=True)

    q_ingest_date_column: str = Field(
        default="date",
        description="Name of the date column",
    )
    q_ingest_delimiter: str = Field(
        default=",",
        description="CSV delimiter",
    )
    q_ingest_date_format: str = Field(
        default="%Y-%m-%d",
        description="Expected date format string",
    )
