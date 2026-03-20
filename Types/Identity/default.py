"""Types/Identity/default.py -- Identity types

Canonical, frozen data with exactly one default form per field.
All fields have defaults. Immutable.
"""

from datetime import datetime, timezone
from uuid import uuid4

from pydantic import BaseModel, ConfigDict


class PortfolioIdentity(BaseModel):
    """Unique identity for a single analysis session.

    Every phase references this identity. The session_id binds
    all phase outputs to one pipeline run.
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
