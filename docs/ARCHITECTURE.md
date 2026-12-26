# OrgWeft Architecture

## Architectural intent

OrgWeft separates formal semantic definitions, source observations, derived assertions, retrieval context and generated insights. The separation is deliberate: ontology terms describe the domain; observations record what a source said or did; assertions represent claims linked to evidence; context bundles are task-specific views; insights are analytical signals that require evidence and may require review.

## Logical components

1. **Ontology manager** — creates RDF/OWL terms, relationships and individuals. Serializes to standard RDF formats and optionally validates SHACL shapes.
2. **Ingestion pipeline** — captures source text as immutable-ish source/event records with content hashes and idempotency keys.
3. **Knowledge store** — SQLite reference implementation for sources, events, entities, assertions and evidence. Storage interfaces are designed for future adapters.
4. **Context compiler** — uses the SQLite FTS5 candidate indexes, then ranks accessible event and assertion records against a query, applies a token budget and assembles a provenance-bearing context bundle. A complete tenant scan preserves correctness on SQLite builds without FTS5.
5. **Semantic capsule builder** — selects ontology terms relevant to a question and packages definitions, domains, ranges and rules for an LLM/agent.
6. **Typed query compiler** — validates a constrained triple-pattern plan against known ontology predicates and executes against an RDFLib graph. It intentionally does not accept arbitrary query strings.
7. **Insight engine** — detects repeated assertions supported by multiple sources and potentially conflicting assertions with overlapping validity periods.
8. **Interfaces** — Python SDK, CLI and optional FastAPI service.

## Canonical data distinctions

- **Source**: where information originated.
- **Event**: captured content or activity, including occurred and recorded times.
- **Entity**: a normalized reference to a person, organization, project, system or other domain object.
- **Assertion**: a proposition, with confidence, status, valid-time interval, recorded time, and evidence references.
- **Evidence**: a quoted span or source location that supports an assertion.
- **Ontology term**: a formal class, property or individual in an ontology.
- **Semantic capsule**: a bounded view of ontology terms selected for a task.
- **Insight**: a finding or hypothesis with evidence, scope and review status.

## Temporal model

Assertions distinguish:

- `valid_from` / `valid_to`: when the proposition applies in the domain.
- `recorded_at`: when OrgWeft recorded the assertion.

This enables basic bitemporal queries. The current implementation supports filtering by valid time and recorded time. It does not yet expose a complete temporal transaction or audit-history interface.

## Retrieval safety

Every source, event, entity, assertion and evidence item is tenant-scoped. Search candidate SQL is tenant-filtered, and the context compiler requires an `AccessContext`; it filters records by tenant and intersection between the caller's allowed labels and the record's labels before constructing returned context. For derived assertions, callers must assign labels no broader than those of their evidence. The starter checks this inheritance constraint when evidence is linked. Source policy changes are explicit through `update_source_policy()`; ordinary source re-ingestion cannot silently broaden or alter the existing source policy.

This is not a complete enterprise authorization model. A production deployment must derive `AccessContext` from authenticated identity and an authoritative policy service, never from untrusted request headers.

## Query safety

The query compiler accepts typed `TriplePattern` objects and checks predicates and referenced terms against the ontology. It executes using RDFLib's triple-pattern API instead of interpolating model-authored query text. Future SPARQL support should use prepared/bound queries, query allowlists, execution timeouts and result limits.

## Planned extensions

- PostgreSQL event store and transactional outbox.
- Neo4j, Neptune, FalkorDB and RDF-store adapters.
- Vector retrieval and hybrid rank fusion.
- Ontology discovery, alignment and modular compilation.
- Query-plan generation with model providers and formal validation.
- Connector SDK and CDC/webhook integrations.
- Ontology change impact analysis and migration runner.
- Policy engine, audit and deletion propagation.
- Evaluation harness for ontology quality, query correctness and context fidelity.
