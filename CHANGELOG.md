# Changelog

## Unreleased

- Preserve RDF term identity across query joins and add datatype/language literal selectors.
- Return typed triples and bindings while retaining the existing string result fields.
- Install the HTTP test client in the development extra so API smoke tests run in CI.

- Make access-label matching explicit, default to restrictive all-of checks, and preserve
  restrictions across derived records.
- Add principal attribution, source authorization, and serialized terminal transitions for
  extraction-proposal review.
- Add reasoner capability contracts and a typed backend-independent semantic IR.
- Make mypy a blocking CI check.
- Add repository audit, governance security notes, and the ontology capability matrix.
- Add adversarial access-policy and proposal-review tests.
- Index SQLite event and assertion search with FTS5 so older matching records remain discoverable.
- Preserve full-corpus search behavior with a complete tenant-scan fallback when FTS5 is unavailable.
- Add versioned competency-question suites, typed per-question RDF fixtures, structural/query evaluation, and a report that keeps answerability separate from ontology adequacy.
- Add suite-versioned quality-gate thresholds for failed, blocked, and warning findings.
- Add a competency-validation CLI example and document unsupported reasoning and unnormalized quality metrics.

## 0.1.0a3

- Add deterministic tenant and access-label scope policy helpers.
- Add provider-independent lexical scoring and ranking helpers.
- Add focused governance and retrieval tests.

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
