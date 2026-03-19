"""Types/Monad/default.py -- Stratum 6: Effect Types (Plasma)

7 orthogonal monads spanning the complete effect space.
Each monad captures an independent dimension of what an IO function DID
beyond its pure return value.

In Python, we use dry-python/returns for monadic composition and
Pydantic models for the effect payloads.
"""

from pydantic import BaseModel, ConfigDict

from Types.Inductive.default import ErrorAxis, PhaseId, SeverityLevel


# -- Monad 1: ErrorMonad (Identity analog) --
class ErrorMonad(BaseModel):
    """Typed failure with orthogonal classification."""

    model_config = ConfigDict(frozen=True)

    ops_error_phase: PhaseId = PhaseId.compose
    ops_error_axis: ErrorAxis = ErrorAxis.data
    ops_error_message: str = ""
    ops_error_severity: SeverityLevel = SeverityLevel.error
    ops_error_timestamp: str = ""
    ops_error_context: str = ""
    ops_error_recoverable: bool = False


# -- Monad 2: TraceMonad (Inductive analog) --
class TraceMonad(BaseModel):
    """Per-operation execution trace event."""

    model_config = ConfigDict(frozen=True)

    ops_trace_phase: PhaseId = PhaseId.compose
    ops_trace_category: str = "lifecycle"
    ops_trace_event: str = ""
    ops_trace_timestamp: str = ""
    ops_trace_duration_ms: float = 0.0
    ops_trace_input: str = ""
    ops_trace_output: str = ""


# -- Monad 3: MetricMonad (Dependent analog) --
class MetricMonad(BaseModel):
    """Numeric measurement emitted alongside ProductOutput."""

    model_config = ConfigDict(frozen=True)

    ops_metric_phase: PhaseId = PhaseId.compose
    ops_metric_category: str = "latency"
    ops_metric_name: str = ""
    ops_metric_value: float = 0.0
    ops_metric_unit: str = ""
    ops_metric_timestamp: str = ""
    ops_metric_tags: str = ""


# -- Monad 4: AlarmMonad (Hom analog) --
class AlarmMonad(BaseModel):
    """Threshold crossing check."""

    model_config = ConfigDict(frozen=True)

    ops_alarm_phase: PhaseId = PhaseId.compose
    ops_alarm_category: str = "ceiling"
    ops_alarm_condition: str = ""
    ops_alarm_observed: float = 0.0
    ops_alarm_threshold: float = 0.0
    ops_alarm_triggered: bool = False
    ops_alarm_timestamp: str = ""


# -- Monad 5: StoreMonad (Product analog) --
class StoreMonad(BaseModel):
    """Artifact persistence configuration."""

    model_config = ConfigDict(frozen=True)

    ops_store_phase: PhaseId = PhaseId.compose
    ops_store_artifact_type: str = ""
    ops_store_path: str = ""
    ops_store_size_bytes: int = 0
    ops_store_format: str = "json"
    ops_store_session_id: str = ""
    ops_store_timestamp: str = ""


# -- Monad 6: AuditMonad (Monad analog) --
class AuditMonad(BaseModel):
    """Provenance: who did what, when, with what authority."""

    model_config = ConfigDict(frozen=True)

    ops_audit_phase: PhaseId = PhaseId.compose
    ops_audit_actor: str = "system"
    ops_audit_action: str = "execute"
    ops_audit_target: str = ""
    ops_audit_authorization: str = "auto"
    ops_audit_previous_state: str = ""
    ops_audit_timestamp: str = ""


# -- Monad 7: ResourceMonad (IO analog) --
class ResourceMonad(BaseModel):
    """Resource lifecycle: allocation, consumption, release."""

    model_config = ConfigDict(frozen=True)

    ops_resource_phase: PhaseId = PhaseId.compose
    ops_resource_category: str = "memory"
    ops_resource_allocated: float = 0.0
    ops_resource_consumed: float = 0.0
    ops_resource_unit: str = "bytes"
    ops_resource_peak_usage: float = 0.0
    ops_resource_timestamp: str = ""
