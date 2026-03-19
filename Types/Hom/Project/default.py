"""Types/Hom/Project/default.py -- ProjectHom

Profunctor domain for Phase 6: Project.
Morphism input specification for output formatting and optional persistence.
"""

from pydantic import BaseModel, ConfigDict, Field

from Types.Inductive.default import OutputFormat


class ProjectHom(BaseModel):
    """Phase 6 input: how to format and optionally persist results."""

    model_config = ConfigDict(frozen=True)

    ops_project_output_format: OutputFormat = Field(
        default=OutputFormat.json,
        description="Output format for results",
    )
    ops_project_store: bool = Field(
        default=False,
        description="Whether to persist results to SQLite",
    )
    ops_project_db_path: str = Field(
        default="quantlite_results.db",
        description="SQLite database path for persistence",
    )
    ops_project_pretty: bool = Field(
        default=True,
        description="Pretty-print JSON output",
    )
