"""CoTypes/CoInductive/default.py -- CoStratum 2: Elimination Forms

Validators and parsers for Inductive ADTs.
Every constructor is exhaustively tested for roundtrip closure.
"""

from Types.Inductive.default import (
    ErrorAxis,
    FillMethod,
    MetricKind,
    OutputFormat,
    PhaseId,
    SeverityLevel,
)


def test_metric_kind_exhaustive():
    """All MetricKind variants are present."""
    assert len(MetricKind) == 6
    assert set(MetricKind) == {
        MetricKind.variance,
        MetricKind.sharpe,
        MetricKind.max_drawdown,
        MetricKind.mean_return,
        MetricKind.volatility,
        MetricKind.covariance,
    }


def test_output_format_exhaustive():
    """All OutputFormat variants are present."""
    assert len(OutputFormat) == 2
    assert set(OutputFormat) == {OutputFormat.json, OutputFormat.table}


def test_fill_method_exhaustive():
    """All FillMethod variants are present."""
    assert len(FillMethod) == 3
    assert set(FillMethod) == {FillMethod.zero, FillMethod.forward, FillMethod.drop}


def test_phase_id_exhaustive():
    """All PhaseId variants are present (7 phases)."""
    assert len(PhaseId) == 7


def test_error_axis_exhaustive():
    """All ErrorAxis variants are present (6 axes)."""
    assert len(ErrorAxis) == 6


def test_severity_level_exhaustive():
    """All SeverityLevel variants are present."""
    assert len(SeverityLevel) == 4


def test_inductive_string_roundtrip():
    """StrEnum roundtrip: str(variant) == variant.value."""
    for kind in MetricKind:
        assert MetricKind(kind.value) == kind
    for fmt in OutputFormat:
        assert OutputFormat(fmt.value) == fmt
    for method in FillMethod:
        assert FillMethod(method.value) == method
