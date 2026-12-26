from datetime import datetime, timezone

import pytest

from orgweft import (
    AccessContext, AssertionRecord, ContextCompiler, EvidenceRecord, IngestionPipeline,
)


def test_ingestion_is_idempotent(store):
    pipeline = IngestionPipeline(store)
    first = pipeline.ingest_text("Project Atlas is approved.", source_uri="file:///atlas.md")
    second = pipeline.ingest_text("Project Atlas is approved.", source_uri="file:///atlas.md")
    assert first.inserted is True
    assert second.inserted is False
    assert first.event.event_id == second.event.event_id


def test_context_returns_only_allowed_labels(store):
    pipeline = IngestionPipeline(store)
    pipeline.ingest_text("Public launch notes", source_uri="file:///public.md", tenant_id="t1")
    pipeline.ingest_text("Confidential launch notes", source_uri="file:///secret.md",
                         tenant_id="t1", access_labels={"confidential"})
    public_bundle = ContextCompiler(store).compile(
        "launch notes", access=AccessContext(tenant_id="t1", allowed_labels={"public"})
    )
    assert len(public_bundle.items) == 1
    assert "Public" in public_bundle.items[0].text


def test_assertion_requires_evidence_and_inherits_acl(store):
    result = IngestionPipeline(store).ingest_text(
        "Project Atlas approved", source_uri="file:///atlas.md", tenant_id="t1",
        access_labels={"internal"},
    )
    evidence = EvidenceRecord(
        tenant_id="t1", source_id=result.source.source_id, event_id=result.event.event_id,
        quote="Project Atlas approved", start_char=0, end_char=22,
        access_labels={"internal"},
    )
    store.add_evidence(evidence)
    assertion = AssertionRecord(
        tenant_id="t1", subject_id="project:atlas", predicate="status",
        object_value="approved", confidence=0.95, status="active",
        evidence_ids=[evidence.evidence_id], access_labels={"internal"},
        valid_from=datetime.now(timezone.utc),
    )
    store.add_assertion(assertion)
    bundle = ContextCompiler(store).compile(
        "project atlas status", access=AccessContext(tenant_id="t1", allowed_labels={"internal"})
    )
    assert any(item.item_type == "assertion" for item in bundle.items)
    assert len(bundle.evidence) == 1


def test_source_policy_tightening_hides_old_events_and_derived_assertions(store):
    pipeline = IngestionPipeline(store)
    result = pipeline.ingest_text("Project Atlas is approved", source_uri="file:///policy.md", tenant_id="t2")
    evidence = EvidenceRecord(tenant_id="t2", source_id=result.source.source_id,
                              event_id=result.event.event_id, quote="approved",
                              access_labels={"public"})
    store.add_evidence(evidence)
    store.add_assertion(AssertionRecord(
        tenant_id="t2", subject_id="project:atlas", predicate="status",
        object_value="approved", status="active", evidence_ids=[evidence.evidence_id],
        access_labels={"public"},
    ))
    # A source policy change must also restrict content and claims captured earlier.
    store.update_source_policy(
        result.source.source_id, tenant_id="t2", access_labels={"confidential"}
    )
    access = AccessContext(tenant_id="t2", allowed_labels={"public"})
    assert ContextCompiler(store).compile("Project Atlas approved", access=access).items == []
    assert store.list_assertions(access) == []


def test_evidence_span_must_match_captured_source(store):
    from orgweft.storage import StoreError
    result = IngestionPipeline(store).ingest_text(
        "The launch was approved", source_uri="file:///evidence.txt", tenant_id="t3"
    )
    evidence = EvidenceRecord(
        tenant_id="t3", source_id=result.source.source_id, event_id=result.event.event_id,
        quote="The launch failed", start_char=0, end_char=17, access_labels={"public"},
    )
    with pytest.raises(StoreError, match="does not match"):
        store.add_evidence(evidence)


def test_source_policy_cannot_change_implicitly_during_ingestion(store):
    from orgweft.storage import StoreError

    pipeline = IngestionPipeline(store)
    result = pipeline.ingest_text(
        "Internal notes", source_uri="file:///locked.md", tenant_id="t4",
        access_labels={"internal"},
    )
    changed = result.source.model_copy(update={"access_labels": {"public"}})
    with pytest.raises(StoreError, match="update_source_policy"):
        store.add_source(changed)


def test_context_is_tenant_isolated(store):
    pipeline = IngestionPipeline(store)
    pipeline.ingest_text("Project Atlas approved", source_uri="file:///tenant-a.md", tenant_id="tenant-a")
    pipeline.ingest_text("Project Atlas rejected", source_uri="file:///tenant-b.md", tenant_id="tenant-b")
    bundle = ContextCompiler(store).compile(
        "Project Atlas", access=AccessContext(tenant_id="tenant-a", allowed_labels={"public"})
    )
    assert len(bundle.items) == 1
    assert "approved" in bundle.items[0].text


def test_assertion_queries_distinguish_valid_time_and_recorded_time(store):
    from datetime import datetime, timezone

    source_event = IngestionPipeline(store).ingest_text(
        "Project Atlas was approved in January.",
        source_uri="file:///temporal.md", tenant_id="temporal",
    )
    evidence = EvidenceRecord(
        tenant_id="temporal", source_id=source_event.source.source_id,
        event_id=source_event.event.event_id, quote="Project Atlas was approved in January.",
        start_char=0, end_char=len("Project Atlas was approved in January."),
    )
    store.add_evidence(evidence)
    assertion = AssertionRecord(
        tenant_id="temporal", subject_id="project:atlas", predicate="status",
        object_value="approved", status="active", evidence_ids=[evidence.evidence_id],
        valid_from=datetime(2026, 1, 1, tzinfo=timezone.utc),
        valid_to=datetime(2026, 1, 31, tzinfo=timezone.utc),
        recorded_at=datetime(2026, 2, 5, tzinfo=timezone.utc),
    )
    store.add_assertion(assertion)
    access = AccessContext(tenant_id="temporal", allowed_labels={"public"})
    assert store.search_assertions(
        "project atlas status", access, valid_at=datetime(2026, 1, 15, tzinfo=timezone.utc),
        recorded_before=datetime(2026, 2, 1, tzinfo=timezone.utc),
    ) == []
    assert len(store.search_assertions(
        "project atlas status", access, valid_at=datetime(2026, 1, 15, tzinfo=timezone.utc),
        recorded_before=datetime(2026, 2, 6, tzinfo=timezone.utc),
    )) == 1
    assert store.search_assertions(
        "project atlas status", access, valid_at=datetime(2026, 2, 1, tzinfo=timezone.utc),
    ) == []
