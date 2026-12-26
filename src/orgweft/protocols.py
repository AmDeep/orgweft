"""Provider and backend protocols for pluggable OrgWeft integrations."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any, Protocol, runtime_checkable

from rdflib import Graph

from orgweft.models import (
    AccessContext, AssertionRecord, EntityRecord, EventRecord, EvidenceRecord,
    SourceDocument, SourceRecord,
)


@runtime_checkable
class KnowledgeStore(Protocol):
    """Persistence contract implemented by the SQLite reference backend."""

    def add_source(self, source: SourceRecord) -> SourceRecord: ...
    def add_event(self, event: EventRecord) -> tuple[EventRecord, bool]: ...
    def add_entity(self, entity: EntityRecord) -> tuple[EntityRecord, bool]: ...
    def add_evidence(self, evidence: EvidenceRecord) -> EvidenceRecord: ...
    def add_assertion(self, assertion: AssertionRecord) -> AssertionRecord: ...
    def search_events(self, query: str, access: AccessContext, *, limit: int = 200) -> list[EventRecord]: ...
    def search_assertions(self, query: str, access: AccessContext, *, limit: int = 200,
                          valid_at=None, recorded_before=None,
                          include_non_active: bool = False) -> list[AssertionRecord]: ...
    def list_assertions(self, access: AccessContext, *, include_non_active: bool = False,
                        limit: int = 1000) -> list[AssertionRecord]: ...
    def get_evidence_for_assertion(self, assertion: AssertionRecord,
                                   access: AccessContext) -> list[EvidenceRecord]: ...


@runtime_checkable
class DocumentConnector(Protocol):
    """Connector contract; implementations should use stable cursors and idempotent IDs."""

    def fetch_changes(self, cursor: str | None = None) -> tuple[list[SourceDocument], str | None]: ...


@runtime_checkable
class StructuredOutputProvider(Protocol):
    """LLM provider contract. Model output is a proposal and must be validated."""

    def generate_structured(
        self, prompt: str, *, schema: dict[str, Any], model: str | None = None
    ) -> dict[str, Any]: ...


@runtime_checkable
class EmbeddingProvider(Protocol):
    def embed(self, texts: Sequence[str]) -> Sequence[Sequence[float]]: ...


@runtime_checkable
class VectorIndex(Protocol):
    def upsert(self, *, tenant_id: str, item_id: str, vector: Sequence[float],
               metadata: dict[str, Any]) -> None: ...

    def search(self, *, tenant_id: str, vector: Sequence[float], limit: int,
               access: AccessContext) -> list[dict[str, Any]]: ...


@runtime_checkable
class OntologyRepository(Protocol):
    def save(self, ontology_id: str, graph: Graph, *, version: str) -> None: ...
    def load(self, ontology_id: str, *, version: str | None = None) -> Graph: ...
