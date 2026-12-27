"""Adversarial regression tests for tenant and access-label boundaries."""

from orgweft.context import ContextCompiler
from orgweft.governance import ScopePolicy
from orgweft.insights import InsightEngine
from orgweft.models import (
    AccessContext,
    AssertionRecord,
    AssertionStatus,
    EvidenceRecord,
)
from orgweft.ingest import IngestionPipeline


def _add_assertion(store, *, tenant: str, uri: str, text: str, subject: str):
    result = IngestionPipeline(store).ingest_text(
        text,
        source_uri=uri,
        tenant_id=tenant,
        access_labels={"public"},
    )
    evidence = EvidenceRecord(
        tenant_id=tenant,
        source_id=result.source.source_id,
        event_id=result.event.event_id,
        quote=text,
        start_char=0,
        end_char=len(text),
        access_labels={"public"},
    )
    store.add_evidence(evidence)
    assertion = AssertionRecord(
        tenant_id=tenant,
        subject_id=subject,
        predicate="status",
        object_value="approved",
        status=AssertionStatus.ACTIVE,
        evidence_ids=[evidence.evidence_id],
        access_labels={"public"},
    )
    store.add_assertion(assertion)
    return result, evidence, assertion


def test_access_label_truth_table_is_tenant_scoped_and_fail_closed():
    access = AccessContext(
        tenant_id="acme",
        allowed_labels={"public", "internal"},
    )
    policy = ScopePolicy(
        tenant_id="acme",
        allowed_labels={"public", "internal"},
    )
    cases = [
        ("acme", {"public"}, True),
        ("acme", {"internal"}, True),
        ("acme", {"public", "secret"}, True),
        ("acme", {"secret"}, False),
        ("acme", set(), False),
        ("other", {"public"}, False),
    ]

    for tenant_id, labels, expected in cases:
        assert access.can_access(tenant_id, labels) is expected
        assert policy.allows(tenant_id=tenant_id, access_labels=labels) is expected


def test_tenant_isolation_covers_search_evidence_assertions_and_context(store):
    _add_assertion(
        store,
        tenant="tenant-a",
        uri="file:///tenant-a.txt",
        text="Tenant A secret marker approved",
        subject="project:shared-name",
    )
    _add_assertion(
        store,
        tenant="tenant-b",
        uri="file:///tenant-b.txt",
        text="Tenant B secret marker rejected",
        subject="project:shared-name",
    )
    access = AccessContext(tenant_id="tenant-a", allowed_labels={"public"})

    events = store.search_events("secret marker", access)
    assertions = store.search_assertions("approved", access)
    bundle = ContextCompiler(store).compile("secret marker", access=access)

    assert len(events) == 1
    assert "Tenant A" in events[0].content
    assert len(assertions) == 1
    assert assertions[0].tenant_id == "tenant-a"
    assert all(item.tenant_id == "tenant-a" for item in bundle.evidence)
    assert all(item.tenant_id == "tenant-a" for item in assertions)


def test_tightened_source_policy_revokes_all_old_derived_reads(store):
    result, evidence, assertion = _add_assertion(
        store,
        tenant="tenant-policy",
        uri="file:///policy-source.txt",
        text="Restricted policy marker approved",
        subject="project:policy",
    )
    store.update_source_policy(
        result.source.source_id,
        tenant_id="tenant-policy",
        access_labels={"confidential"},
    )
    public_access = AccessContext(
        tenant_id="tenant-policy",
        allowed_labels={"public"},
    )

    assert store.search_events("restricted marker", public_access) == []
    assert store.get_evidence(evidence.evidence_id, access=public_access) is None
    assert store.search_assertions("restricted marker", public_access) == []
    assert store.list_assertions(public_access) == []
    assert ContextCompiler(store).compile(
        "restricted marker", access=public_access
    ).items == []
    # The assertion is derived from this source, so its identifiers and value
    # must not escape even if its own stored label is still "public".
    assert assertion.object_value not in repr(
        ContextCompiler(store).compile("restricted marker", access=public_access)
    )


def test_insight_requires_all_supporting_sources_to_remain_visible(store):
    first, _, _ = _add_assertion(
        store,
        tenant="tenant-insight",
        uri="file:///public-support.txt",
        text="Public evidence says Atlas approved",
        subject="project:atlas",
    )
    second, _, _ = _add_assertion(
        store,
        tenant="tenant-insight",
        uri="file:///restricted-support.txt",
        text="Restricted evidence says Atlas approved",
        subject="project:atlas",
    )
    store.update_source_policy(
        second.source.source_id,
        tenant_id="tenant-insight",
        access_labels={"confidential"},
    )
    public_access = AccessContext(
        tenant_id="tenant-insight",
        allowed_labels={"public"},
    )

    visible_assertions = store.list_assertions(public_access)
    findings = InsightEngine(store).detect(public_access, min_sources=2)

    assert len(visible_assertions) == 1
    assert visible_assertions[0].tenant_id == "tenant-insight"
    assert first.source.source_id in {
        evidence.source_id
        for evidence in store.get_evidence_for_assertion(
            visible_assertions[0], public_access
        )
    }
    assert not any(
        finding.insight_type == "repeated_assertion" for finding in findings
    )
    assert all(finding.tenant_id == "tenant-insight" for finding in findings)
