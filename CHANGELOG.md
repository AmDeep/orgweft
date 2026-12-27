# Changelog

## 0.1.0a3

- Add deterministic tenant and access-label scope policy helpers.
- Add provider-independent lexical scoring and ranking helpers.
- Add focused governance and retrieval tests.
- Reconcile access-label intersection/subset semantics as documented alternative-tag
  (OR) semantics.
- Add repository audit and governance security documentation.
- Add an explicit security threat model and adversarial access-policy regression tests.
- Add OW-001–OW-043 repository issue/status map.

## 0.1.0a2

- Align runtime and API version metadata with package metadata.
- Link package index project pages from the README.

All notable changes to this project are documented here.

## Development history (not a released version)

### Added
- Initial package-ready OrgWeft foundation.
- RDF/OWL ontology authoring and serialization primitives.
- Optional SHACL validation integration.
- SQLite persistence for sources, events, entities, assertions and evidence.
- Tenant- and label-aware context retrieval.
- Semantic capsule generation and typed graph query plans.
- Evidence-linked conflict and repeated-assertion insight detection.
- CLI, optional FastAPI service, tests and GitHub Actions workflows.

### Scope note
This is an alpha foundation. It does not yet include production connectors, a complete OWL 2 DL reasoner,
a general natural-language-to-query model, or a production identity and authorization service.
