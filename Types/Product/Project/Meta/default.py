"""Types/Product/Project/Meta/default.py -- ProjectMeta"""

from pydantic import BaseModel, ConfigDict


class ProjectMeta(BaseModel):
    model_config = ConfigDict(frozen=True)

    ops_project_timestamp: str = ""
    ops_project_duration_ms: float = 0.0
    ops_project_output_format: str = ""
