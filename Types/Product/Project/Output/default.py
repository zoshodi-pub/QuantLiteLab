"""Types/Product/Project/Output/default.py -- ProjectOutput"""

from pydantic import BaseModel, ConfigDict


class ProjectOutput(BaseModel):
    """Phase 6 output: formatted result and optional persistence record."""

    model_config = ConfigDict(frozen=True)

    ops_project_json_result: str = ""
    ops_project_stored: bool = False
    ops_project_db_record_id: int = -1
