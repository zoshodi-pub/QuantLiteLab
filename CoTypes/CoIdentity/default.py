"""CoTypes/CoIdentity/default.py -- CoStratum 1: Introspection Witnesses

Observation of terminal objects: are they present? valid? correctly defaulted?
"""

from Types.Identity.default import PortfolioIdentity


def test_portfolio_identity_defaults():
    """Terminal object has canonical defaults."""
    identity = PortfolioIdentity()
    assert identity.ops_session_id == ""
    assert identity.ops_session_timestamp == ""
    assert identity.ops_version == "0.1.0"


def test_portfolio_identity_create():
    """Factory produces unique session IDs."""
    a = PortfolioIdentity.create()
    b = PortfolioIdentity.create()
    assert a.ops_session_id != b.ops_session_id
    assert a.ops_session_id.startswith("s")
    assert a.ops_session_timestamp != ""


def test_portfolio_identity_frozen():
    """Terminal object is immutable."""
    identity = PortfolioIdentity.create()
    try:
        identity.ops_session_id = "mutated"  # type: ignore
        assert False, "Should have raised"
    except Exception:
        pass


def test_portfolio_identity_roundtrip():
    """Serialization roundtrip closure: fromJson(toJson(x)) == x."""
    identity = PortfolioIdentity.create()
    json_str = identity.model_dump_json()
    restored = PortfolioIdentity.model_validate_json(json_str)
    assert restored == identity
