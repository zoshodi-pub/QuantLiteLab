"""Types/Identity/default.py -- Stratum 1: Terminal Objects (BEC)

Terminal objects with one canonical inhabitant. Zero degrees of freedom.
All fields have defaults. Frozen (immutable).
"""

from datetime import datetime, timezone
from uuid import uuid4

from pydantic import BaseModel, ConfigDict


class PortfolioIdentity(BaseModel):
    """Terminal object: one canonical form per analysis session.

    Every phase references this identity. The session_id is the unique
    witness binding all phase artifacts to a single pipeline run.
    """

    model_config = ConfigDict(frozen=True)

    ops_session_id: str = ""
    ops_session_timestamp: str = ""
    ops_version: str = "0.1.0"

    @staticmethod
    def create() -> "PortfolioIdentity":
        """Generate a fresh identity with unique session ID."""
        now = datetime.now(timezone.utc)
        return PortfolioIdentity(
            ops_session_id=f"s{uuid4().hex[:12]}",
            ops_session_timestamp=now.isoformat(),
        )
