from orgweft.governance import ScopePolicy
from orgweft.retrieve import lexical_score, rank_texts


def test_scope_policy_requires_tenant_and_allowed_labels():
    policy = ScopePolicy(tenant_id="acme", allowed_labels={"internal", "public"})

    assert policy.allows(tenant_id="acme", access_labels={"public"})
    assert not policy.allows(tenant_id="other", access_labels={"public"})
    assert not policy.allows(tenant_id="acme", access_labels={"secret"})


def test_lexical_retrieval_ranks_relevant_text_first():
    texts = ["unrelated notes", "Project Atlas status approved"]

    assert lexical_score("Project Atlas", texts[1]) > lexical_score("Project Atlas", texts[0])
    assert rank_texts("Project Atlas", texts)[0][1] == texts[1]
