from orgweft.models import AccessContext
from orgweft.governance import ScopePolicy
from orgweft.retrieve import lexical_score, rank_texts


def test_scope_policy_requires_tenant_and_allowed_labels():
    policy = ScopePolicy(tenant_id="acme", allowed_labels={"internal", "public"})

    assert policy.allows(tenant_id="acme", access_labels={"public"})
    assert policy.allows(tenant_id="acme", access_labels={"public", "other"})
    assert not policy.allows(tenant_id="other", access_labels={"public"})
    assert not policy.allows(tenant_id="acme", access_labels={"secret"})
    assert not policy.allows(tenant_id="acme", access_labels=set())


def test_access_context_and_scope_policy_share_or_label_semantics():
    access = AccessContext(tenant_id="acme", allowed_labels={"internal", "public"})
    policy = ScopePolicy(tenant_id="acme", allowed_labels={"internal", "public"})

    for tenant_id, labels, expected in (
        ("acme", {"public", "secret"}, True),
        ("acme", {"secret"}, False),
        ("acme", set(), False),
        ("other", {"public"}, False),
    ):
        assert access.can_access(tenant_id, labels) is expected
        assert policy.allows(tenant_id=tenant_id, access_labels=labels) is expected


def test_lexical_retrieval_ranks_relevant_text_first():
    texts = ["unrelated notes", "Project Atlas status approved"]

    assert lexical_score("Project Atlas", texts[1]) > lexical_score("Project Atlas", texts[0])
    assert rank_texts("Project Atlas", texts)[0][1] == texts[1]
