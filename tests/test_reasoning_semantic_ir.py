import pytest

from orgweft import (
    OWLProfile,
    ReasonerCapabilities,
    SemanticIRFilter,
    SemanticQueryIR,
    UnsupportedReasonerAdapter,
)


def test_unsupported_reasoner_is_explicit():
    adapter = UnsupportedReasonerAdapter()

    assert adapter.supported_profiles() == (OWLProfile.UNKNOWN,)
    assert adapter.capabilities.consistency is False
    with pytest.raises(NotImplementedError, match="unsupported"):
        adapter.check_consistency(None)  # type: ignore[arg-type]


def test_reasoner_capabilities_are_declared_separately():
    capabilities = ReasonerCapabilities(consistency=True)

    assert capabilities.consistency
    assert not capabilities.classification
    assert not capabilities.entailment
    assert not capabilities.explanations


def test_semantic_ir_contract_is_typed_and_bounded():
    query = SemanticQueryIR(
        intent="find projects",
        entities=["Project"],
        relations=["ownsProject"],
        projections=["Project"],
        filters=[SemanticIRFilter(variable="status", datatype="string", equals="active")],
        limit=25,
    )

    assert query.limit == 25
    assert query.filters[0].variable == "status"

    with pytest.raises(ValueError):
        SemanticQueryIR(intent="find projects", limit=0)
