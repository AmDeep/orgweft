"""Typed public contracts for executable competency questions."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from rdflib import BNode, Literal as RDFLiteral, URIRef
from rdflib.namespace import OWL
from rdflib.term import Identifier

from orgweft.models import QueryPlan


class CompetencyModel(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)


def _absolute_uri(value: str) -> str:
    if not value.startswith(("http://", "https://", "urn:")):
        raise ValueError("value must be an absolute http(s) or urn URI")
    return value


class CQPropertyRequirement(CompetencyModel):
    property_uri: str
    kind: Literal["object_property", "datatype_property"]
    domain_uri: str | None = None
    range_uri: str | None = None
    required_characteristics: list[
        Literal[
            "functional",
            "inverse_functional",
            "transitive",
            "symmetric",
            "asymmetric",
            "reflexive",
            "irreflexive",
        ]
    ] = Field(default_factory=list)

    @field_validator("property_uri", "domain_uri", "range_uri")
    @classmethod
    def absolute_uris(cls, value: str | None) -> str | None:
        return _absolute_uri(value) if value is not None else None

    @model_validator(mode="after")
    def characteristics_match_property_kind(self) -> "CQPropertyRequirement":
        if self.kind == "datatype_property" and any(
            characteristic != "functional"
            for characteristic in self.required_characteristics
        ):
            raise ValueError(
                "datatype properties only support the functional characteristic here"
            )
        return self


_PROPERTY_CHARACTERISTICS = {
    "functional": OWL.FunctionalProperty,
    "inverse_functional": OWL.InverseFunctionalProperty,
    "transitive": OWL.TransitiveProperty,
    "symmetric": OWL.SymmetricProperty,
    "asymmetric": OWL.AsymmetricProperty,
    "reflexive": OWL.ReflexiveProperty,
    "irreflexive": OWL.IrreflexiveProperty,
}


class CQHierarchyRequirement(CompetencyModel):
    child_uri: str
    ancestor_uri: str

    @field_validator("child_uri", "ancestor_uri")
    @classmethod
    def absolute_uris(cls, value: str) -> str:
        return _absolute_uri(value)


class CQRequirement(CompetencyModel):
    required_classes: list[str] = Field(default_factory=list)
    required_properties: list[CQPropertyRequirement] = Field(default_factory=list)
    hierarchy_constraints: list[CQHierarchyRequirement] = Field(default_factory=list)

    @field_validator("required_classes")
    @classmethod
    def absolute_class_uris(cls, values: list[str]) -> list[str]:
        return [_absolute_uri(value) for value in values]


class CQFixtureTriple(CompetencyModel):
    subject_kind: Literal["iri", "blank_node"] = "iri"
    subject_value: str = Field(min_length=1)
    predicate_uri: str
    object_kind: Literal["iri", "blank_node", "literal"]
    object_value: str
    datatype_uri: str | None = None
    language: str | None = None

    @field_validator("predicate_uri", "datatype_uri")
    @classmethod
    def absolute_uris(cls, value: str | None) -> str | None:
        return _absolute_uri(value) if value is not None else None

    @model_validator(mode="after")
    def literal_metadata_matches_term_kind(self) -> "CQFixtureTriple":
        if self.subject_kind == "iri":
            _absolute_uri(self.subject_value)
        if self.object_kind == "iri":
            _absolute_uri(self.object_value)
        elif self.object_kind == "blank_node" and not self.object_value:
            raise ValueError("blank-node object_value must not be empty")
        if self.object_kind != "literal" and (self.datatype_uri or self.language):
            raise ValueError("datatype_uri and language are only valid for literal objects")
        if self.datatype_uri and self.language:
            raise ValueError("a literal cannot declare both datatype_uri and language")
        if self.language and not self.language.strip():
            raise ValueError("language must not be empty")
        return self

    def as_triple(self) -> tuple[Identifier, URIRef, Identifier]:
        subject: Identifier = (
            URIRef(self.subject_value)
            if self.subject_kind == "iri"
            else BNode(self.subject_value)
        )
        if self.object_kind == "iri":
            object_term: Identifier = URIRef(self.object_value)
        elif self.object_kind == "blank_node":
            object_term = BNode(self.object_value)
        else:
            object_term = RDFLiteral(
                self.object_value,
                datatype=URIRef(self.datatype_uri) if self.datatype_uri else None,
                lang=self.language,
            )
        return subject, URIRef(self.predicate_uri), object_term


class CQFixture(CompetencyModel):
    """Small typed RDF fixtures kept separate from shared schema and data graphs."""

    schema_triples: list[CQFixtureTriple] = Field(default_factory=list)
    instance_triples: list[CQFixtureTriple] = Field(default_factory=list)


class CQQuery(CompetencyModel):
    """A typed query expectation; arbitrary query-language strings are not accepted."""

    plan: QueryPlan
    required_variables: list[str] = Field(default_factory=list)
    expected_term_types: dict[str, Literal["iri", "blank_node", "literal"]] = Field(
        default_factory=dict
    )
    min_bindings: int | None = Field(default=None, ge=0)
    max_bindings: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def query_variables_are_referenced(self) -> "CQQuery":
        pattern_variables = {
            variable
            for pattern in self.plan.patterns
            for variable in (pattern.subject_var, pattern.object_var)
            if variable is not None
        }
        expected = set(self.required_variables) | set(self.expected_term_types)
        missing = expected - pattern_variables
        if missing:
            raise ValueError(
                "CQ query expectations reference unbound variables: "
                + ", ".join(sorted(missing))
            )
        if (
            self.min_bindings is not None
            and self.max_bindings is not None
            and self.min_bindings > self.max_bindings
        ):
            raise ValueError("min_bindings must not exceed max_bindings")
        return self


class CompetencyQuestion(CompetencyModel):
    cq_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
    wording: str = Field(min_length=1)
    intent: str = Field(min_length=1)
    domain: str = Field(min_length=1)
    priority: int = Field(default=3, ge=1, le=5)
    owner: str | None = None
    status: Literal["draft", "active", "retired"] = "active"
    tags: list[str] = Field(default_factory=list)
    version: int = Field(default=1, ge=1)
    source_refs: list[str] = Field(default_factory=list)
    requirements: CQRequirement = Field(default_factory=CQRequirement)
    fixture: CQFixture | None = None
    query: CQQuery | None = None
    required_reasoning_profile: str | None = None


class CQQualityGate(CompetencyModel):
    """Versioned suite thresholds for CI pass/fail decisions."""

    max_failed_questions: int = Field(default=0, ge=0)
    max_blocked_questions: int = Field(default=0, ge=0)
    max_warning_findings: int | None = Field(default=None, ge=0)


class CompetencyQuestionSuite(CompetencyModel):
    suite_id: str = Field(min_length=1)
    version: str = Field(min_length=1)
    questions: list[CompetencyQuestion] = Field(min_length=1)
    quality_gate: CQQualityGate = Field(default_factory=CQQualityGate)

    @model_validator(mode="after")
    def question_ids_are_unique(self) -> "CompetencyQuestionSuite":
        question_ids = [question.cq_id for question in self.questions]
        if len(question_ids) != len(set(question_ids)):
            raise ValueError("cq_id values must be unique within a suite")
        return self


class CQFinding(CompetencyModel):
    code: str
    severity: Literal["error", "warning", "unsupported"]
    message: str
    term_uri: str | None = None


class CQTrace(CompetencyModel):
    cq_id: str
    question_version: int
    question_status: Literal["draft", "active", "retired"]
    source_refs: list[str] = Field(default_factory=list)
    class_uris: list[str] = Field(default_factory=list)
    property_uris: list[str] = Field(default_factory=list)
    property_requirements: list[CQPropertyRequirement] = Field(default_factory=list)
    hierarchy_constraints: list[CQHierarchyRequirement] = Field(default_factory=list)
    query_predicates: list[str] = Field(default_factory=list)
    fixture_schema_triples: int = 0
    fixture_instance_triples: int = 0


class CQExecutionResult(CompetencyModel):
    cq_id: str
    question_version: int
    question_status: Literal["draft", "active", "retired"]
    status: Literal["passed", "failed", "blocked"]
    structural_adequacy: Literal["passed", "failed"]
    logical_adequacy: Literal["not_evaluated", "unsupported"]
    query_adequacy: Literal["not_evaluated", "passed", "failed"]
    answerability: Literal["not_evaluated", "answerable", "no_instance_data"]
    matched_bindings: int | None = None
    runtime_ms: float = Field(ge=0)
    trace: CQTrace
    findings: list[CQFinding] = Field(default_factory=list)


class OntologyQualityReport(CompetencyModel):
    suite_id: str
    suite_version: str
    quality_gate: CQQualityGate
    ontology_uri: str | None = None
    raw_metrics: dict[str, int] = Field(default_factory=dict)
    normalized_metrics: dict[str, float] = Field(default_factory=dict)
    findings: list[CQFinding] = Field(default_factory=list)
    results: list[CQExecutionResult] = Field(default_factory=list)
    unsupported_checks: list[str] = Field(default_factory=list)
    tool_versions: dict[str, str] = Field(default_factory=dict)
    quality_gate_passed: bool = True

    @model_validator(mode="after")
    def calculate_quality_gate(self) -> "OntologyQualityReport":
        passed = (
            self.raw_metrics.get("failed_questions", 0)
            <= self.quality_gate.max_failed_questions
            and self.raw_metrics.get("blocked_questions", 0)
            <= self.quality_gate.max_blocked_questions
        )
        if self.quality_gate.max_warning_findings is not None:
            passed = passed and (
                sum(finding.severity == "warning" for finding in self.findings)
                <= self.quality_gate.max_warning_findings
            )
        object.__setattr__(self, "quality_gate_passed", passed)
        return self

    @property
    def exit_code(self) -> int:
        """Return a CI-friendly code based on the suite's quality-gate thresholds."""
        return 0 if self.quality_gate_passed else 1
