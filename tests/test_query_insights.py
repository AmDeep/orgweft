from datetime import datetime, timezone

import pytest
from orgweft import AccessContext, AssertionRecord, EvidenceRecord, IngestionPipeline, InsightEngine, OntologyManager, QueryCompiler, QueryPlan
from orgweft.models import TriplePattern
from orgweft.query import QueryPlanError


def test_typed_query_executes_known_predicate():
    ontology = OntologyManager("https://example.org/test/", "Test")
    person = ontology.add_class("Person")
    project = ontology.add_class("Project")
    owns = ontology.add_object_property("owns", domain=person, range=project)
    ontology.add_individual("alice", person)
    ontology.add_individual("p1", project)
    ontology.graph.add((ontology.uri("alice"), owns, ontology.uri("p1")))
    plan = QueryPlan(question="Who owns p1?", patterns=[TriplePattern(predicate_uri=str(owns))])
    result = QueryCompiler(ontology.graph).execute(plan)
    assert len(result.triples) == 1


def test_query_rejects_undeclared_predicate():
    ontology = OntologyManager("https://example.org/test/", "Test")
    plan = QueryPlan(question="bad", patterns=[TriplePattern(predicate_uri="https://evil.example/p")])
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
