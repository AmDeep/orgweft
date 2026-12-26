# Changelog

## Unreleased

- Preserve RDF term identity across query joins and add datatype/language literal selectors.
- Return typed triples and bindings while retaining the existing string result fields.
- Install the HTTP test client in the development extra so API smoke tests run in CI.

## 0.1.0a3

- Add explicit unsupported reasoner/profiles contract and typed backend-independent semantic IR.

- Add deterministic tenant and access-label scope policy helpers.
- Add provider-independent lexical scoring and ranking helpers.
- Add focused governance and retrieval tests.

## 0.1.0a2

- Align runtime and API version metadata with package metadata.
- Link package index project pages from the README.

All notable changes to this project are documented here.

## [0.1.0] - 2026-12-26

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
