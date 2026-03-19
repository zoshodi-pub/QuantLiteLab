"""Types/Inductive/default.py -- Stratum 2: ADT / Sum Types (Crystalline)

Finite zero-argument constructors. Every string-that-is-an-enum lives here.
Discrete, exhaustible, decidable equality.
"""

from enum import StrEnum


class MetricKind(StrEnum):
    """Finite enumeration of computable risk metrics."""

    variance = "variance"
    sharpe = "sharpe"
    max_drawdown = "max_drawdown"
    mean_return = "mean_return"
    volatility = "volatility"
    covariance = "covariance"


class OutputFormat(StrEnum):
    """Finite enumeration of output formats."""

    json = "json"
    table = "table"


class FillMethod(StrEnum):
    """Finite enumeration of missing data fill strategies."""

    zero = "zero"
    forward = "forward"
    drop = "drop"


class PhaseId(StrEnum):
    """Finite enumeration of pipeline phases."""

    discovery = "discovery"
    ingest = "ingest"
    transform = "transform"
    solve = "solve"
    eval = "eval"
    project = "project"
    compose = "compose"


class ErrorAxis(StrEnum):
    """Orthogonal error classification axes."""

    network = "network"
    auth = "auth"
    data = "data"
    computation = "computation"
    resource = "resource"
    configuration = "configuration"


class SeverityLevel(StrEnum):
    """Error severity levels."""

    info = "info"
    warning = "warning"
    error = "error"
    critical = "critical"
