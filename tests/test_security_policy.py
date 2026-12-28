"""Adversarial regression tests for tenant and access-label boundaries."""

import pytest

from orgweft.context import ContextCompiler
from orgweft.governance import ScopePolicy
from orgweft.insights import InsightEngine
from orgweft.models import (
    AccessLabelMatchMode,
    AccessContext,
    AssertionRecord,
    AssertionStatus,
    EvidenceRecord,
    SourceRecord,
)
from orgweft.ingest import IngestionPipeline
from orgweft.storage import SQLiteStore, StoreError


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
        ("acme", {"public"}, True, True),
        ("acme", {"internal"}, True, True),
        ("acme", {"public", "secret"}, False, True),
        ("acme", {"secret"}, False, False),
        ("acme", set(), False, False),
        ("other", {"public"}, False, False),
    ]

    any_access = AccessContext(
        tenant_id="acme",
        allowed_labels={"public", "internal"},
    )
    any_policy = ScopePolicy(
        tenant_id="acme",
        allowed_labels={"public", "internal"},
        match_mode=AccessLabelMatchMode.ANY_OF,
    )
    for tenant_id, labels, all_expected, any_expected in cases:
        assert access.can_access(tenant_id, labels) is all_expected
        assert policy.allows(tenant_id=tenant_id, access_labels=labels) is all_expected
        assert any_access.can_access(
            tenant_id, labels, match_mode=AccessLabelMatchMode.ANY_OF
        ) is any_expected
        assert any_policy.allows(
            tenant_id=tenant_id, access_labels=labels
        ) is any_expected


def test_all_of_derived_assertion_requires_union_of_evidence_labels():
    store = SQLiteStore(":memory:")
    evidence_ids = []
    for source_id, labels in (
        ("source-public", {"public"}),
        ("source-confidential", {"confidential"}),
    ):
        store.add_source(
            SourceRecord(
                source_id=source_id,
                tenant_id="acme",
                uri=f"file:///{source_id}.txt",
                checksum=source_id,
                access_labels=labels,
            )
        )
        evidence = EvidenceRecord(
            tenant_id="acme",
            source_id=source_id,
            access_labels=labels,
        )
        store.add_evidence(evidence)
        evidence_ids.append(evidence.evidence_id)

    too_broad = AssertionRecord(
        tenant_id="acme",
        subject_id="project:atlas",
        predicate="status",
        object_value="approved",
        status=AssertionStatus.ACTIVE,
        evidence_ids=evidence_ids,
        access_labels={"public"},
    )
    with pytest.raises(StoreError, match="cannot be broader"):
        store.add_assertion(too_broad)

    protected = too_broad.model_copy(
        update={"assertion_id": "protected-assertion", "access_labels": {"public", "confidential"}}
    )
    store.add_assertion(protected)
    assert store.list_assertions(
        AccessContext(tenant_id="acme", allowed_labels={"public"})
    ) == []
    assert len(
        store.list_assertions(
            AccessContext(
                tenant_id="acme",
                allowed_labels={"public", "confidential"},
            )
        )
    ) == 1
    store.close()


def test_any_of_derived_assertion_uses_only_shared_audience_labels():
    store = SQLiteStore(":memory:", label_match_mode=AccessLabelMatchMode.ANY_OF)
    evidence_ids = []
    for source_id, labels in (
        ("source-public-internal", {"public", "internal"}),
        ("source-public-secret", {"public", "secret"}),
    ):
        store.add_source(
            SourceRecord(
                source_id=source_id,
                tenant_id="acme",
                uri=f"file:///{source_id}.txt",
                checksum=source_id,
                access_labels=labels,
            )
        )
        evidence = EvidenceRecord(
            tenant_id="acme",
            source_id=source_id,
            access_labels=labels,
        )
        store.add_evidence(evidence)
        evidence_ids.append(evidence.evidence_id)

    assertion = AssertionRecord(
        tenant_id="acme",
        subject_id="project:atlas",
        predicate="status",
        object_value="approved",
        status=AssertionStatus.ACTIVE,
        evidence_ids=evidence_ids,
        access_labels={"public"},
    )
    store.add_assertion(assertion)
    assert len(
        store.list_assertions(
            AccessContext(tenant_id="acme", allowed_labels={"public"})
        )
    ) == 1
    assert store.list_assertions(
        AccessContext(tenant_id="acme", allowed_labels={"internal"})
    ) == []
    store.close()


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
