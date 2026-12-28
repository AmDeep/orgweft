"""Canonical, provider-independent data contracts used across OrgWeft."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Literal as TypingLiteral
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class OrgWeftModel(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True, use_enum_values=True, validate_default=True)


class AssertionStatus(str, Enum):
    PROPOSED = "proposed"
    ACTIVE = "active"
    DISPUTED = "disputed"
    SUPERSEDED = "superseded"
    RETRACTED = "retracted"
    REJECTED = "rejected"


class ProposalStatus(str, Enum):
    PROPOSED = "proposed"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUPERSEDED = "superseded"


class AccessLabelMatchMode(str, Enum):
    """How record labels are interpreted by an access policy."""

    ALL_OF = "all_of"
    ANY_OF = "any_of"


class ExtractionProposal(OrgWeftModel):
    """A non-authoritative extraction awaiting deterministic review."""

    proposal_id: str = Field(default_factory=lambda: str(uuid4()))
    tenant_id: str = "default"
    source_id: str
    source_revision: str
    proposal_type: str = Field(min_length=1)
    payload: dict[str, Any] = Field(default_factory=dict)
    evidence_start: int | None = Field(default=None, ge=0)
    evidence_end: int | None = Field(default=None, ge=0)
    evidence_quote: str | None = None
    extraction_method: str
    extraction_version: str | None = None
    model_identifier: str | None = None
    prompt_identifier: str | None = None
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    access_labels: set[str] = Field(default_factory=lambda: {"public"})
    status: ProposalStatus = ProposalStatus.PROPOSED
    proposed_by: str | None = None
    reviewer_id: str | None = None
    review_note: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
    reviewed_at: datetime | None = None

    @field_validator("evidence_end")
    @classmethod
    def evidence_end_after_start(cls, value: int | None, info: Any) -> int | None:
        start = info.data.get("evidence_start")
        if (value is None) != (start is None):
            raise ValueError("evidence_start and evidence_end must be supplied together")
        if value is not None and start is not None and value < start:
            raise ValueError("evidence_end must not be earlier than evidence_start")
        return value


class SourceDocument(OrgWeftModel):
    """Normalized payload emitted by a connector before persistence."""

    source_uri: str
    content: str = Field(min_length=1)
    source_type: str = "text"
    title: str | None = None
    tenant_id: str = "default"
    access_labels: set[str] = Field(default_factory=lambda: {"public"})
    occurred_at: datetime | None = None
    actor: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class SourceRecord(OrgWeftModel):
    source_id: str = Field(default_factory=lambda: str(uuid4()))
    tenant_id: str = "default"
    source_type: str = "text"
    uri: str
    title: str | None = None
    checksum: str
    captured_at: datetime = Field(default_factory=utc_now)
    access_labels: set[str] = Field(default_factory=lambda: {"public"})
    metadata: dict[str, Any] = Field(default_factory=dict)


class EventRecord(OrgWeftModel):
    event_id: str = Field(default_factory=lambda: str(uuid4()))
    tenant_id: str = "default"
    source_id: str
    event_type: str = "observation"
    content: str
    occurred_at: datetime | None = None
    recorded_at: datetime = Field(default_factory=utc_now)
    actor: str | None = None
    tags: list[str] = Field(default_factory=list)
    access_labels: set[str] = Field(default_factory=lambda: {"public"})
    idempotency_key: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class EntityRecord(OrgWeftModel):
    entity_id: str = Field(default_factory=lambda: str(uuid4()))
    tenant_id: str = "default"
    canonical_name: str
    entity_type: str = "Entity"
    aliases: list[str] = Field(default_factory=list)
    description: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
    metadata: dict[str, Any] = Field(default_factory=dict)


class EvidenceRecord(OrgWeftModel):
    evidence_id: str = Field(default_factory=lambda: str(uuid4()))
    tenant_id: str = "default"
    source_id: str
    event_id: str | None = None
    start_char: int | None = Field(default=None, ge=0)
    end_char: int | None = Field(default=None, ge=0)
    quote: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
    access_labels: set[str] = Field(default_factory=lambda: {"public"})
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("end_char")
    @classmethod
    def end_after_start(cls, value: int | None, info: Any) -> int | None:
        start = info.data.get("start_char")
        if (value is None) != (start is None):
            raise ValueError("start_char and end_char must be supplied together")
        if value is not None and start is not None and value < start:
            raise ValueError("end_char must be greater than or equal to start_char")
        return value


class AssertionRecord(OrgWeftModel):
    assertion_id: str = Field(default_factory=lambda: str(uuid4()))
    tenant_id: str = "default"
    subject_id: str
    predicate: str
    object_entity_id: str | None = None
    object_value: str | None = None
    object_datatype: str | None = None
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    status: AssertionStatus = AssertionStatus.PROPOSED
    valid_from: datetime | None = None
    valid_to: datetime | None = None
    recorded_at: datetime = Field(default_factory=utc_now)
    evidence_ids: list[str] = Field(default_factory=list)
    access_labels: set[str] = Field(default_factory=lambda: {"public"})
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("valid_to")
    @classmethod
    def valid_interval(cls, value: datetime | None, info: Any) -> datetime | None:
        start = info.data.get("valid_from")
        if value is not None and start is not None and value < start:
            raise ValueError("valid_to must not be earlier than valid_from")
        return value

    @field_validator("object_value")
    @classmethod
    def require_object(cls, value: str | None, info: Any) -> str | None:
        entity = info.data.get("object_entity_id")
        if value is None and entity is None:
            raise ValueError("Either object_value or object_entity_id is required")
        if value is not None and entity is not None:
            raise ValueError("Specify object_value or object_entity_id, not both")
        return value


class AccessContext(OrgWeftModel):
    """Caller scope supplied by a trusted application boundary."""

    tenant_id: str
    principal_id: str | None = None
    allowed_labels: set[str] = Field(default_factory=lambda: {"public"})

    def can_access(
        self,
        tenant_id: str,
        labels: set[str] | list[str],
        *,
        match_mode: AccessLabelMatchMode = AccessLabelMatchMode.ALL_OF,
    ) -> bool:
        mode = AccessLabelMatchMode(match_mode)
        record_labels = set(labels)
        if self.tenant_id != tenant_id or not record_labels:
            return False
        if mode is AccessLabelMatchMode.ALL_OF:
            return record_labels.issubset(self.allowed_labels)
        return bool(self.allowed_labels.intersection(record_labels))


class ContextItem(OrgWeftModel):
    item_id: str
    item_type: str
    text: str
    score: float = 0.0
    evidence_ids: list[str] = Field(default_factory=list)
    source_ids: list[str] = Field(default_factory=list)
    recorded_at: datetime | None = None
    valid_from: datetime | None = None
    valid_to: datetime | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class ContextBundle(OrgWeftModel):
    query: str
    tenant_id: str
    generated_at: datetime = Field(default_factory=utc_now)
    items: list[ContextItem] = Field(default_factory=list)
    evidence: list[EvidenceRecord] = Field(default_factory=list)
    estimated_tokens: int = 0
    truncated: bool = False
    limitations: list[str] = Field(default_factory=list)


class SemanticTerm(OrgWeftModel):
    uri: str
    term_type: str
    local_name: str
    label: str | None = None
    definition: str | None = None
    domain: list[str] = Field(default_factory=list)
    range: list[str] = Field(default_factory=list)
    parents: list[str] = Field(default_factory=list)
    characteristics: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    matched_terms: list[str] = Field(default_factory=list)


class SemanticCapsule(OrgWeftModel):
    query: str
    ontology_uri: str
    ontology_name: str
    generated_at: datetime = Field(default_factory=utc_now)
    terms: list[SemanticTerm] = Field(default_factory=list)
    instructions: list[str] = Field(default_factory=list)
    estimated_tokens: int = 0
    omitted_term_count: int = 0


class TriplePattern(OrgWeftModel):
    subject_uri: str | None = None
    subject_var: str | None = None
    predicate_uri: str
    object_literal: str | None = None
    object_datatype_uri: str | None = None
    object_language: str | None = None
    object_uri: str | None = None
    object_var: str | None = None

    @model_validator(mode="after")
    def valid_selectors(self) -> "TriplePattern":
        if (self.subject_uri is None) == (self.subject_var is None):
            raise ValueError("specify exactly one of subject_uri or subject_var")
        object_selectors = sum(
            value is not None for value in (self.object_uri, self.object_literal, self.object_var)
        )
        if object_selectors > 1:
            raise ValueError("specify at most one object selector")
        if self.object_datatype_uri is not None or self.object_language is not None:
            if self.object_literal is None:
                raise ValueError("literal datatype and language require object_literal")
        if self.object_datatype_uri is not None and self.object_language is not None:
            raise ValueError("specify object_datatype_uri or object_language, not both")
        return self

    @field_validator("object_uri")
    @classmethod
    def absolute_object_uri(cls, value: str | None) -> str | None:
        if value is not None and not value.startswith(("http://", "https://", "urn:")):
            raise ValueError("object_uri must be an absolute URI")
        return value

    @field_validator("object_datatype_uri")
    @classmethod
    def absolute_object_datatype_uri(cls, value: str | None) -> str | None:
        if value is not None and not value.startswith(("http://", "https://", "urn:")):
            raise ValueError("object_datatype_uri must be an absolute URI")
        return value

    @field_validator("object_language")
    @classmethod
    def normalized_object_language(cls, value: str | None) -> str | None:
        if value is not None:
            if not value.strip() or any(character.isspace() for character in value):
                raise ValueError("object_language must be a non-empty language tag")
            return value.lower()
        return value

    @field_validator("subject_uri")
    @classmethod
    def absolute_subject_uri(cls, value: str | None) -> str | None:
        if value is not None and not value.startswith(("http://", "https://", "urn:")):
            raise ValueError("subject_uri must be an absolute URI")
        return value

    @field_validator("predicate_uri")
    @classmethod
    def absolute_predicate_uri(cls, value: str) -> str:
        if not value.startswith(("http://", "https://", "urn:")):
            raise ValueError("predicate_uri must be an absolute URI")
        return value

    @field_validator("object_var")
    @classmethod
    def named_object_variable(cls, value: str | None) -> str | None:
        if value is not None and not value.isidentifier():
            raise ValueError("object_var must be a valid identifier")
        return value

    @field_validator("subject_var")
    @classmethod
    def named_subject_variable(cls, value: str | None) -> str | None:
        if value is not None and not value.isidentifier():
            raise ValueError("subject_var must be a valid identifier")
        return value


class QueryPlan(OrgWeftModel):
    question: str
    patterns: list[TriplePattern] = Field(min_length=1, max_length=20)
    limit: int = Field(default=100, ge=1, le=1000)
    explanation: str | None = None


class RDFTermValue(OrgWeftModel):
    term_type: TypingLiteral["iri", "blank_node", "literal"]
    value: str
    datatype_uri: str | None = None
    language: str | None = None


class QueryTriple(OrgWeftModel):
    subject: RDFTermValue
    predicate: RDFTermValue
    object: RDFTermValue


class QueryResult(OrgWeftModel):
    question: str
    triples: list[tuple[str, str, str]] = Field(default_factory=list)
    bindings: list[dict[str, str]] = Field(default_factory=list)
    typed_triples: list[QueryTriple] = Field(default_factory=list)
    typed_bindings: list[dict[str, RDFTermValue]] = Field(default_factory=list)
    truncated: bool = False


class SemanticIRFilter(OrgWeftModel):
    variable: str
    datatype: str | None = None
    equals: str | float | int | bool | None = None


class SemanticQueryIR(OrgWeftModel):
    """Backend-independent semantic query proposal."""

    intent: str = Field(min_length=1)
    entities: list[str] = Field(default_factory=list)
    relations: list[str] = Field(default_factory=list)
    projections: list[str] = Field(default_factory=list)
    filters: list[SemanticIRFilter] = Field(default_factory=list)
    limit: int = Field(default=100, ge=1, le=1000)
    explanation: str | None = None


class InsightRecord(OrgWeftModel):
    insight_id: str = Field(default_factory=lambda: str(uuid4()))
    tenant_id: str
    insight_type: str
    title: str
    description: str
    severity: str = "info"
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    assertion_ids: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    status: str = "needs_review"
    detected_at: datetime = Field(default_factory=utc_now)
    metadata: dict[str, Any] = Field(default_factory=dict)
