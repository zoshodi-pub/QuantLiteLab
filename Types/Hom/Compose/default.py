"""Types/Hom/Compose/default.py -- ComposeHom

Profunctor domain for Phase 7: Compose.
Top-level morphism composing all sub-phase Homs.
"""

from pydantic import BaseModel, ConfigDict, Field

from Types.Hom.Discovery.default import DiscoveryHom
from Types.Hom.Eval.default import EvalHom
from Types.Hom.Ingest.default import IngestHom
from Types.Hom.Project.default import ProjectHom
from Types.Hom.Solve.default import SolveHom
from Types.Hom.Transform.default import TransformHom


class ComposeHom(BaseModel):
    """Phase 7 input: all sub-phase Homs composed into the pipeline specification."""

    model_config = ConfigDict(frozen=True)

    ops_compose_discovery: DiscoveryHom = Field(
        default_factory=DiscoveryHom,
        description="Discovery phase configuration",
    )
    ops_compose_ingest: IngestHom = Field(
        default_factory=IngestHom,
        description="Ingest phase configuration",
    )
    ops_compose_transform: TransformHom = Field(
        default_factory=TransformHom,
        description="Transform phase configuration",
    )
    ops_compose_solve: SolveHom = Field(
        default_factory=SolveHom,
        description="Solve phase configuration",
    )
    ops_compose_eval: EvalHom = Field(
        default_factory=EvalHom,
        description="Eval phase configuration",
    )
    ops_compose_project: ProjectHom = Field(
        default_factory=ProjectHom,
        description="Project phase configuration",
    )
