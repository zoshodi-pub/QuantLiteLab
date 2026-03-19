"""CoTypes/Comonad/default.py -- CoStratum 6: Observation Traces

Tests for the 7 orthogonal Monad types -- validates their structure and defaults.
"""

from Types.Monad.default import (
    AlarmMonad,
    AuditMonad,
    ErrorMonad,
    MetricMonad,
    ResourceMonad,
    StoreMonad,
    TraceMonad,
)
from Types.Inductive.default import ErrorAxis, PhaseId, SeverityLevel


def test_error_monad_defaults():
    """ErrorMonad has valid defaults."""
    e = ErrorMonad()
    assert e.ops_error_phase == PhaseId.compose
    assert e.ops_error_axis == ErrorAxis.data
    assert e.ops_error_severity == SeverityLevel.error
    assert e.ops_error_recoverable is False


def test_trace_monad_defaults():
    """TraceMonad has valid defaults."""
    t = TraceMonad()
    assert t.ops_trace_phase == PhaseId.compose
    assert t.ops_trace_category == "lifecycle"


def test_metric_monad_defaults():
    """MetricMonad has valid defaults."""
    m = MetricMonad()
    assert m.ops_metric_value == 0.0
    assert m.ops_metric_unit == ""


def test_alarm_monad_defaults():
    """AlarmMonad has valid defaults."""
    a = AlarmMonad()
    assert a.ops_alarm_triggered is False


def test_store_monad_defaults():
    """StoreMonad has valid defaults."""
    s = StoreMonad()
    assert s.ops_store_format == "json"


def test_audit_monad_defaults():
    """AuditMonad has valid defaults."""
    a = AuditMonad()
    assert a.ops_audit_actor == "system"
    assert a.ops_audit_action == "execute"


def test_resource_monad_defaults():
    """ResourceMonad has valid defaults."""
    r = ResourceMonad()
    assert r.ops_resource_unit == "bytes"


def test_all_monads_frozen():
    """All 7 monads are immutable."""
    import pytest

    monads = [
        ErrorMonad(),
        TraceMonad(),
        MetricMonad(),
        AlarmMonad(),
        StoreMonad(),
        AuditMonad(),
        ResourceMonad(),
    ]
    for m in monads:
        with pytest.raises(Exception):
            m.ops_error_phase = "mutated"  # type: ignore


def test_all_monads_roundtrip():
    """All 7 monads pass serialization roundtrip."""
    monads = [
        ErrorMonad(),
        TraceMonad(),
        MetricMonad(),
        AlarmMonad(),
        StoreMonad(),
        AuditMonad(),
        ResourceMonad(),
    ]
    for m in monads:
        json_str = m.model_dump_json()
        cls = type(m)
        restored = cls.model_validate_json(json_str)
        assert restored == m
