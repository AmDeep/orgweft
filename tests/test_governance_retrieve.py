from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from orgweft.models import (
    AccessContext,
    AccessLabelMatchMode,
    ExtractionProposal,
    ProposalStatus,
    SourceRecord,
)
from orgweft.governance import ScopePolicy
from orgweft.retrieve import lexical_score, rank_texts
from orgweft.storage import SQLiteStore, StoreError


def test_scope_policy_requires_tenant_and_allowed_labels():
    policy = ScopePolicy(tenant_id="acme", allowed_labels={"internal", "public"})

    assert policy.allows(tenant_id="acme", access_labels={"public"})
    assert not policy.allows(tenant_id="acme", access_labels={"public", "other"})
    assert not policy.allows(tenant_id="other", access_labels={"public"})
    assert not policy.allows(tenant_id="acme", access_labels={"secret"})
    assert not policy.allows(tenant_id="acme", access_labels=set())
def test_access_context_and_scope_policy_share_explicit_label_semantics():
    access = AccessContext(tenant_id="acme", allowed_labels={"internal", "public"})
    policy = ScopePolicy(tenant_id="acme", allowed_labels={"internal", "public"})

    for tenant_id, labels, all_expected, any_expected in (
        ("acme", {"public", "secret"}, False, True),
        ("acme", {"secret"}, False, False),
        ("acme", {"public"}, True, True),
        ("acme", set(), False, False),
        ("other", {"public"}, False, False),
    ):
        assert access.can_access(tenant_id, labels) is all_expected
        assert policy.allows(tenant_id=tenant_id, access_labels=labels) is all_expected
        assert access.can_access(
            tenant_id, labels, match_mode=AccessLabelMatchMode.ANY_OF
        ) is any_expected
        any_policy = ScopePolicy(
            tenant_id="acme",
            allowed_labels={"internal", "public"},
            match_mode=AccessLabelMatchMode.ANY_OF,
        )
        assert any_policy.allows(tenant_id=tenant_id, access_labels=labels) is any_expected


def test_lexical_retrieval_ranks_relevant_text_first():
    texts = ["unrelated notes", "Project Atlas status approved"]

    assert lexical_score("Project Atlas", texts[1]) > lexical_score("Project Atlas", texts[0])
    assert rank_texts("Project Atlas", texts)[0][1] == texts[1]


def test_extraction_proposal_review_lifecycle():
    store = SQLiteStore(":memory:")
    source = store.add_source(SourceRecord(
        source_id="source-1",
        tenant_id="acme",
        uri="file:///notes.md",
        checksum="revision-1",
    ))
    proposal = ExtractionProposal(
        tenant_id="acme",
        source_id=source.source_id,
        source_revision=source.checksum,
        proposal_type="entity",
        payload={"name": "Atlas"},
        extraction_method="test",
        access_labels={"public"},
    )

    creator = AccessContext(
        tenant_id="acme",
        principal_id="creator-1",
        allowed_labels={"public"},
    )
    store.add_extraction_proposal(proposal, access=creator)
    reviewed = store.review_extraction_proposal(
        proposal.proposal_id,
        access=AccessContext(
            tenant_id="acme",
            principal_id="reviewer-1",
            allowed_labels={"public"},
        ),
        status=ProposalStatus.APPROVED,
        review_note="accepted",
    )

    assert reviewed is not None
    assert reviewed.status == ProposalStatus.APPROVED
    assert reviewed.reviewer_id == "reviewer-1"
    assert reviewed.proposed_by == "creator-1"
    store.close()


def test_extraction_proposal_must_match_source_revision():
    store = SQLiteStore(":memory:")
    source = store.add_source(SourceRecord(
        source_id="source-1",
        tenant_id="acme",
        uri="file:///notes.md",
        checksum="revision-1",
    ))
    proposal = ExtractionProposal(
        tenant_id="acme",
        source_id=source.source_id,
        source_revision="revision-old",
        proposal_type="entity",
        extraction_method="test",
    )

    with pytest.raises(StoreError, match="revision"):
        store.add_extraction_proposal(
            proposal,
            access=AccessContext(tenant_id="acme", principal_id="creator-1"),
        )
    store.close()


def test_proposal_creation_requires_source_access_and_inherits_restrictions():
    store = SQLiteStore(":memory:")
    source = store.add_source(
        SourceRecord(
            source_id="restricted-source",
            tenant_id="acme",
            uri="file:///restricted.md",
            checksum="revision-1",
            access_labels={"internal", "legal"},
        )
    )
    proposal = ExtractionProposal(
        tenant_id="acme",
        source_id=source.source_id,
        source_revision=source.checksum,
        proposal_type="entity",
        extraction_method="test",
        access_labels={"public"},
    )

    with pytest.raises(StoreError, match="unavailable"):
        store.add_extraction_proposal(
            proposal,
            access=AccessContext(
                tenant_id="acme",
                principal_id="public-user",
                allowed_labels={"public"},
            ),
        )

    authorized = AccessContext(
        tenant_id="acme",
        principal_id="internal-user",
        allowed_labels={"internal", "legal"},
    )
    with pytest.raises(StoreError, match="unavailable"):
        store.add_extraction_proposal(
            proposal,
            access=AccessContext(
                tenant_id="acme",
                allowed_labels={"internal", "legal"},
            ),
        )
    with pytest.raises(StoreError, match="broader"):
        store.add_extraction_proposal(proposal, access=authorized)
    terminal = proposal.model_copy(
        update={"status": ProposalStatus.APPROVED, "reviewer_id": "forged-reviewer"}
    )
    with pytest.raises(StoreError, match="unreviewed"):
        store.add_extraction_proposal(terminal, access=authorized)
    store.close()


def test_proposal_review_checks_current_source_policy_and_principal():
    store = SQLiteStore(":memory:")
    source = store.add_source(
        SourceRecord(
            source_id="source-1",
            tenant_id="acme",
            uri="file:///notes.md",
            checksum="revision-1",
        )
    )
    proposal = ExtractionProposal(
        tenant_id="acme",
        source_id=source.source_id,
        source_revision=source.checksum,
        proposal_type="entity",
        extraction_method="test",
    )
    creator = AccessContext(
        tenant_id="acme",
        principal_id="creator-1",
        allowed_labels={"public"},
    )
    store.add_extraction_proposal(proposal, access=creator)
    reviewer = AccessContext(
        tenant_id="acme",
        principal_id="reviewer-1",
        allowed_labels={"public"},
    )

    with pytest.raises(StoreError, match="principal"):
        store.review_extraction_proposal(
            proposal.proposal_id,
            access=AccessContext(tenant_id="acme", allowed_labels={"public"}),
            status=ProposalStatus.APPROVED,
        )
    store.update_source_policy(
        source.source_id,
        tenant_id="acme",
        access_labels={"confidential"},
    )
    with pytest.raises(StoreError, match="unavailable or has changed"):
        store.review_extraction_proposal(
            proposal.proposal_id,
            access=reviewer,
            status=ProposalStatus.APPROVED,
        )
    store.close()


def test_concurrent_proposal_reviews_allow_only_one_transition(tmp_path):
    database = tmp_path / "proposals.sqlite3"
    first_store = SQLiteStore(database)
    second_store = SQLiteStore(database)
    source = first_store.add_source(
        SourceRecord(
            source_id="source-1",
            tenant_id="acme",
            uri="file:///notes.md",
            checksum="revision-1",
        )
    )
    proposal = ExtractionProposal(
        tenant_id="acme",
        source_id=source.source_id,
        source_revision=source.checksum,
        proposal_type="entity",
        extraction_method="test",
    )
    first_store.add_extraction_proposal(
        proposal,
        access=AccessContext(
            tenant_id="acme",
            principal_id="creator-1",
            allowed_labels={"public"},
        ),
    )
    barrier = Barrier(2)

    def review(store: SQLiteStore, principal_id: str) -> str:
        barrier.wait()
        try:
            result = store.review_extraction_proposal(
                proposal.proposal_id,
                access=AccessContext(
                    tenant_id="acme",
                    principal_id=principal_id,
                    allowed_labels={"public"},
                ),
                status=ProposalStatus.APPROVED,
            )
            return "reviewed" if result else "not-visible"
        except StoreError:
            return "rejected"

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(
            pool.map(
                lambda pair: review(*pair),
                [
                    (first_store, "reviewer-a"),
                    (second_store, "reviewer-b"),
                ],
            )
        )

    assert outcomes.count("reviewed") == 1
    assert outcomes.count("rejected") == 1
    first_store.close()
    second_store.close()


def test_sqlite_store_persists_access_label_mode(tmp_path):
    database = tmp_path / "mode.sqlite3"
    configured = SQLiteStore(database, label_match_mode=AccessLabelMatchMode.ANY_OF)
    configured.close()

    with pytest.raises(StoreError, match="persisted database mode"):
        SQLiteStore(database)

    reopened = SQLiteStore(database, label_match_mode=AccessLabelMatchMode.ANY_OF)
    reopened.close()
