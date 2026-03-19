"""CoTypes/CoDependent/default.py -- CoStratum 3: Schema Conformance Validators

Validates that Dependent types conform to their schema constraints.
"""

import pytest

from Types.Dependent.default import RiskDependent
from Types.Inductive.default import FillMethod


def test_risk_dependent_defaults():
    """All defaults are within bounds."""
    rd = RiskDependent()
    assert 0.0 <= rd.q_risk_free_rate <= 0.5
    assert 1 <= rd.q_trading_days <= 366
    assert 2 <= rd.q_rolling_window <= 252
    assert rd.q_fill_method == FillMethod.zero
    assert 0.0 <= rd.q_weight_tolerance <= 0.01
    assert 2 <= rd.q_min_observations <= 500


def test_risk_dependent_bounds_lower():
    """Lower bounds are enforced."""
    with pytest.raises(Exception):
        RiskDependent(q_risk_free_rate=-0.01)
    with pytest.raises(Exception):
        RiskDependent(q_trading_days=0)
    with pytest.raises(Exception):
        RiskDependent(q_rolling_window=1)


def test_risk_dependent_bounds_upper():
    """Upper bounds are enforced."""
    with pytest.raises(Exception):
        RiskDependent(q_risk_free_rate=0.6)
    with pytest.raises(Exception):
        RiskDependent(q_trading_days=400)
    with pytest.raises(Exception):
        RiskDependent(q_rolling_window=300)


def test_risk_dependent_frozen():
    """Dependent type is immutable."""
    rd = RiskDependent()
    with pytest.raises(Exception):
        rd.q_risk_free_rate = 0.1  # type: ignore


def test_risk_dependent_roundtrip():
    """Serialization roundtrip closure."""
    rd = RiskDependent(q_risk_free_rate=0.05, q_trading_days=250)
    json_str = rd.model_dump_json()
    restored = RiskDependent.model_validate_json(json_str)
    assert restored == rd
