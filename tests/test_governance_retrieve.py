from orgweft.models import AccessContext, ExtractionProposal, ProposalStatus, SourceRecord
from orgweft.governance import ScopePolicy
from orgweft.retrieve import lexical_score, rank_texts
from orgweft.storage import SQLiteStore, StoreError


def test_scope_policy_requires_tenant_and_allowed_labels():
    policy = ScopePolicy(tenant_id="acme", allowed_labels={"internal", "public"})

    assert policy.allows(tenant_id="acme", access_labels={"public"})
    assert policy.allows(tenant_id="acme", access_labels={"public", "other"})
    assert not policy.allows(tenant_id="other", access_labels={"public"})
    assert not policy.allows(tenant_id="acme", access_labels={"secret"})
    assert not policy.allows(tenant_id="acme", access_labels=set())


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

    store.add_extraction_proposal(proposal)
    reviewed = store.review_extraction_proposal(
        proposal.proposal_id,
        access=AccessContext(tenant_id="acme", allowed_labels={"public"}),
        status=ProposalStatus.APPROVED,
        reviewer_id="reviewer-1",
        review_note="accepted",
    )

    assert reviewed is not None
    assert reviewed.status == ProposalStatus.APPROVED
    assert reviewed.reviewer_id == "reviewer-1"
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

    try:
        store.add_extraction_proposal(proposal)
        assert False, "stale source revision should be rejected"
    except StoreError:
        pass
    store.close()
