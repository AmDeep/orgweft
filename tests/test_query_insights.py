from datetime import datetime, timezone

import pytest
from pydantic import ValidationError
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF

from orgweft import AccessContext, AssertionRecord, EvidenceRecord, IngestionPipeline, InsightEngine, OntologyManager, QueryCompiler, QueryPlan
from orgweft.models import TriplePattern
from orgweft.query import QueryPlanError

XSD_INTEGER = URIRef("http://www.w3.org/2001/XMLSchema#integer")
XSD_STRING = URIRef("http://www.w3.org/2001/XMLSchema#string")
RDF_LANG_STRING = "http://www.w3.org/1999/02/22-rdf-syntax-ns#langString"


def test_typed_query_executes_known_predicate():
    ontology = OntologyManager("https://example.org/test/", "Test")
    person = ontology.add_class("Person")
    project = ontology.add_class("Project")
    owns = ontology.add_object_property("owns", domain=person, range=project)
    ontology.add_individual("alice", person)
    ontology.add_individual("p1", project)
    ontology.graph.add((ontology.uri("alice"), owns, ontology.uri("p1")))
    plan = QueryPlan(
        question="Who owns p1?",
        patterns=[TriplePattern(subject_var="owner", predicate_uri=str(owns), object_var="project")],
    )
    result = QueryCompiler(ontology.graph).execute(plan)
    assert len(result.triples) == 1


def test_query_rejects_undeclared_predicate():
    ontology = OntologyManager("https://example.org/test/", "Test")
    plan = QueryPlan(
        question="bad",
        patterns=[
            TriplePattern(
                subject_var="subject",
                predicate_uri="https://evil.example/p",
                object_var="object",
            )
        ],
    )
    with pytest.raises(QueryPlanError):
        QueryCompiler(ontology.graph).execute(plan)


def test_insight_engine_flags_conflicting_active_values(store):
    pipeline = IngestionPipeline(store)
    evidence_ids = []
    for idx, text in enumerate(["Project status approved", "Project status blocked"]):
        result = pipeline.ingest_text(text, source_uri=f"file:///source-{idx}.txt", tenant_id="t")
        ev = EvidenceRecord(tenant_id="t", source_id=result.source.source_id,
                            event_id=result.event.event_id, quote=text,
                            access_labels={"public"})
        store.add_evidence(ev)
        evidence_ids.append(ev.evidence_id)
    for idx, status in enumerate(["approved", "blocked"]):
        store.add_assertion(AssertionRecord(
            tenant_id="t", subject_id="project:atlas", predicate="status",
            object_value=status, status="active", confidence=0.9,
            evidence_ids=[evidence_ids[idx]], access_labels={"public"},
            valid_from=datetime(2026, 1, 1, tzinfo=timezone.utc),
        ))
    findings = InsightEngine(store).detect(AccessContext(tenant_id="t"))
    assert any(item.insight_type == "potential_conflict" for item in findings)


def test_query_compiler_joins_multiple_patterns():
    ontology = OntologyManager("https://example.org/join/", "Join test")
    person = ontology.add_class("Person")
    project = ontology.add_class("Project")
    owns = ontology.add_object_property("owns", domain=person, range=project)
    has_status = ontology.add_datatype_property("status", domain=project)
    alice = ontology.add_individual("alice", person)
    atlas = ontology.add_individual("atlas", project)
    ontology.add_relationship(alice, owns, atlas)
    ontology.add_literal(atlas, has_status, "active")
    plan = QueryPlan(question="Find project owned by Alice and its status", patterns=[
        TriplePattern(subject_var="person", predicate_uri=str(owns), object_var="project"),
        TriplePattern(subject_var="project", predicate_uri=str(has_status), object_literal="active"),
    ])
    result = QueryCompiler(ontology.graph).execute(plan)
    assert result.bindings == [{"person": str(alice), "project": str(atlas)}]


def test_active_assertion_without_evidence_is_rejected(store):
    from orgweft.storage import StoreError
    with pytest.raises(StoreError):
        store.add_assertion(AssertionRecord(
            tenant_id="t", subject_id="project:atlas", predicate="status",
            object_value="approved", status="active",
        ))


def test_triple_pattern_requires_one_subject_selector_and_nonconflicting_objects():
    with pytest.raises(ValidationError, match="exactly one of subject_uri or subject_var"):
        TriplePattern(predicate_uri="https://example.org/p")
    with pytest.raises(ValidationError, match="exactly one of subject_uri or subject_var"):
        TriplePattern(
            subject_uri="https://example.org/s",
            subject_var="subject",
            predicate_uri="https://example.org/p",
        )
    with pytest.raises(ValidationError, match="at most one object selector"):
        TriplePattern(
            subject_var="subject",
            predicate_uri="https://example.org/p",
            object_uri="https://example.org/o",
            object_var="object",
        )


def test_query_joins_preserve_iri_vs_literal_identity():
    graph = Graph()
    knows = URIRef("https://example.org/knows")
    label = URIRef("https://example.org/label")
    graph.add((knows, RDF.type, OWL.ObjectProperty))
    graph.add((label, RDF.type, OWL.DatatypeProperty))
    iri_owner = URIRef("https://example.org/owner/iri")
    literal_owner = URIRef("https://example.org/owner/literal")
    shared = URIRef("https://example.org/shared")
    graph.add((iri_owner, knows, shared))
    graph.add((literal_owner, knows, Literal(str(shared), datatype=XSD_STRING, normalize=False)))
    graph.add((shared, label, Literal("connected", normalize=False)))

    plan = QueryPlan(
        question="Which owner connects to the shared node?",
        patterns=[
            TriplePattern(subject_var="owner", predicate_uri=str(knows), object_var="value"),
            TriplePattern(subject_var="value", predicate_uri=str(label), object_literal="connected"),
        ],
    )
    result = QueryCompiler(graph).execute(plan)

    assert result.bindings == [{"owner": str(iri_owner), "value": str(shared)}]
    assert result.typed_bindings[0]["value"].term_type == "iri"


def test_repeated_variable_requires_same_rdf_term_not_same_string():
    graph = Graph()
    predicate = URIRef("https://example.org/related")
    graph.add((predicate, RDF.type, OWL.ObjectProperty))
    subject = URIRef("https://example.org/shared")
    graph.add((subject, predicate, Literal(str(subject), datatype=XSD_STRING, normalize=False)))

    plan = QueryPlan(
        question="Find a node related to itself",
        patterns=[
            TriplePattern(
                subject_var="same",
                predicate_uri=str(predicate),
                object_var="same",
            )
        ],
    )

    result = QueryCompiler(graph).execute(plan)

    assert result.bindings == []
    assert result.typed_bindings == []


def test_query_matches_exact_datatype_and_language_literal_terms():
    graph = Graph()
    label = URIRef("https://example.org/label")
    graph.add((label, RDF.type, OWL.DatatypeProperty))
    subject = URIRef("https://example.org/subject")
    graph.add((subject, label, Literal("hello", lang="en", normalize=False)))
    graph.add((subject, label, Literal("hello", lang="fr", normalize=False)))
    graph.add((subject, label, Literal("01", datatype=XSD_INTEGER, normalize=False)))
    graph.add((subject, label, Literal("1", datatype=XSD_INTEGER, normalize=False)))

    language_plan = QueryPlan(
        question="Find the English label",
        patterns=[
            TriplePattern(
                subject_uri=str(subject),
                predicate_uri=str(label),
                object_literal="hello",
                object_language="EN",
            )
        ],
    )
    integer_plan = QueryPlan(
        question="Find the lexical integer 01",
        patterns=[
            TriplePattern(
                subject_uri=str(subject),
                predicate_uri=str(label),
                object_literal="01",
                object_datatype_uri=str(XSD_INTEGER),
            )
        ],
    )

    language_result = QueryCompiler(graph).execute(language_plan)
    integer_result = QueryCompiler(graph).execute(integer_plan)

    assert language_result.triples == [(str(subject), str(label), "hello")]
    assert language_result.typed_triples[0].object.language == "en"
    assert language_result.typed_triples[0].object.datatype_uri == RDF_LANG_STRING
    assert integer_result.triples == [(str(subject), str(label), "01")]
    assert integer_result.typed_triples[0].object.value == "01"
    assert integer_result.typed_triples[0].object.datatype_uri == str(XSD_INTEGER)


def test_literal_selector_must_match_property_kind():
    ontology = OntologyManager("https://example.org/typed/", "Typed query")
    person = ontology.add_class("Person")
    project = ontology.add_class("Project")
    owns = ontology.add_object_property("owns", domain=person, range=project)
    owner = ontology.add_individual("owner", person)
    plan = QueryPlan(
        question="Invalid literal filter on an object property",
        patterns=[
            TriplePattern(
                subject_uri=str(owner),
                predicate_uri=str(owns),
                object_literal="project",
            )
        ],
    )

    with pytest.raises(QueryPlanError, match="object_literal requires a datatype property"):
        QueryCompiler(ontology.graph).execute(plan)

    ontology.graph.add((owner, owns, Literal("not an individual", normalize=False)))
    variable_plan = QueryPlan(
        question="Object-property variables must bind RDF resources",
        patterns=[
            TriplePattern(
                subject_uri=str(owner),
                predicate_uri=str(owns),
                object_var="target",
            )
        ],
    )
    assert QueryCompiler(ontology.graph).execute(variable_plan).triples == []


def test_query_rejects_malformed_language_tags():
    graph = Graph()
    label = URIRef("https://example.org/label")
    graph.add((label, RDF.type, OWL.DatatypeProperty))
    plan = QueryPlan(
        question="Reject malformed language tags before execution",
        patterns=[
            TriplePattern(
                subject_uri="https://example.org/subject",
                predicate_uri=str(label),
                object_literal="hello",
                object_language="en!",
            )
        ],
    )

    with pytest.raises(QueryPlanError, match="valid language tag"):
        QueryCompiler(graph).execute(plan)
