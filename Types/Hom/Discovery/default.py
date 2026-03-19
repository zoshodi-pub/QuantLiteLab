"""Types/Hom/Discovery/default.py -- DiscoveryHom

Profunctor domain for Phase 1: Discovery.
Morphism input specification for CSV validation and schema sniffing.
"""

from pydantic import BaseModel, ConfigDict, Field


class DiscoveryHom(BaseModel):
    """Phase 1 input: what to discover about the CSV source."""

    model_config = ConfigDict(frozen=True)

    q_discovery_csv_path: str = Field(
        default="data/sample_portfolio.csv",
        description="Path to the portfolio returns CSV file",
    )
    q_discovery_delimiter: str = Field(
        default=",",
        description="CSV delimiter character",
    )
    q_discovery_date_column: str = Field(
        default="date",
        description="Name of the date column in the CSV",
    )
