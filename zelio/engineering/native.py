"""Phase 3 evidence types retained for API compatibility with the native CLI."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class SimulationRequest:
    model: str
    language: str
    project_sha256: str
    scenario_id: str
    # Signals are mapped to confirmed native endpoints by the future adapter.
    samples: tuple[tuple[int, bool, tuple[tuple[str, bool], ...]], ...]


@dataclass(frozen=True)
class NativeEvidence:
    editor_version: str
    adapter_version: str
    model: str
    language: str
    project_sha256: str
    scenario_id: str
    outputs_by_sample: tuple[tuple[int, tuple[str, ...]], ...]


class OfflineNativeSimulator(Protocol):
    def simulate(self, request: SimulationRequest) -> NativeEvidence:
        """Observe simulation only. The interface exposes no device transfer or live control."""
        ...


def matches_request(request: SimulationRequest, evidence: NativeEvidence) -> bool:
    return (
        bool(evidence.editor_version.strip() and evidence.adapter_version.strip())
        and request.model == evidence.model and request.language == evidence.language
        and request.project_sha256 == evidence.project_sha256
        and request.scenario_id == evidence.scenario_id
        and tuple(sample[0] for sample in request.samples)
        == tuple(sample[0] for sample in evidence.outputs_by_sample)
    )
