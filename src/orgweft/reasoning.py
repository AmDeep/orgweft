"""Reasoner capability contracts and conservative profile declarations."""

from __future__ import annotations

from enum import Enum
from typing import Protocol

from rdflib import Graph


class OWLProfile(str, Enum):
    UNKNOWN = "unknown"
    EL = "el"
    QL = "ql"
    RL = "rl"
    DL = "dl"


class ReasonerCapabilities:
    def __init__(
        self,
        *,
        consistency: bool = False,
        classification: bool = False,
        entailment: bool = False,
        explanations: bool = False,
    ) -> None:
        self.consistency = consistency
        self.classification = classification
        self.entailment = entailment
        self.explanations = explanations


class ReasonerAdapter(Protocol):
    @property
    def capabilities(self) -> ReasonerCapabilities: ...

    def supported_profiles(self) -> tuple[OWLProfile, ...]: ...

    def check_consistency(self, graph: Graph) -> dict[str, object]: ...


class UnsupportedReasonerAdapter:
    """Explicit in-package declaration when no reasoner adapter is configured."""

    @property
    def capabilities(self) -> ReasonerCapabilities:
        return ReasonerCapabilities()

    def supported_profiles(self) -> tuple[OWLProfile, ...]:
        return (OWLProfile.UNKNOWN,)

    def check_consistency(self, graph: Graph) -> dict[str, object]:
        raise NotImplementedError(
            "No reasoner adapter is configured; full OWL reasoning is unsupported"
        )
