# OrgWeft Roadmap and GitHub Issue Backlog

This is a dependency-ordered backlog. Issues should be moved to GitHub Projects as separate work items. A feature is not complete until its acceptance criteria and regression tests pass.

## M0 — Foundations and competitive validation

### OW-001: Build reproducible competitor capability and benchmark matrix
- **Priority:** P0 · **Labels:** research, benchmark
- Pin Semantica, Graphiti, GraphRAG and a vector-only RAG baseline.
- Compare ontology creation, question coverage, schema-constrained query generation, context fidelity, update cost, provenance and retrieval quality.
- Record versions, hardware, models, prompts, token usage and source datasets.
- **Acceptance:** a public benchmark protocol, reproducible scripts and baseline report; no superiority claims without measured results.

### OW-002: Specify canonical ontology and knowledge contracts
- **Priority:** P0 · **Labels:** architecture, core
- Define stable models for ontology artifacts, terms, sources, events, entities, assertions, evidence, decisions and insights.
- Define identifier, tenant, timestamp, status and provenance conventions.
- **Acceptance:** schema documentation, serialization fixtures and compatibility tests.

### OW-003: Define supported semantic standards and reasoning profiles
- **Priority:** P0 · **Labels:** ontology, standards
- Define RDF/RDFS/OWL 2 profile support, SHACL validation, SKOS vocabularies, PROV-O provenance and OWL-Time alignment.
- Document unsupported OWL constructs and reasoner completeness boundaries.
- **Acceptance:** standards matrix and conformance tests for every claimed feature.

### OW-004: Define architecture and storage adapter contracts
- **Priority:** P0 · **Labels:** architecture, storage
- Define event, graph, vector and ontology repository protocols.
- Specify transaction and consistency expectations.
- **Acceptance:** adapter contract tests and one reference backend per interface.

## M1 — Standards-based ontology foundation

### OW-005: Complete ontology authoring API
- **Priority:** P0 · **Labels:** ontology, core
- Add class/property/individual APIs, annotations, namespaces, imports, equivalent/disjoint classes, inverse properties and restrictions.
- **Acceptance:** round-trip Turtle, RDF/XML and JSON-LD fixtures without loss of supported semantics.

### OW-006: SHACL shape management and validation reports
- **Priority:** P0 · **Labels:** ontology, validation
- Load, validate, serialize and explain SHACL reports.
- **Acceptance:** conforms/non-conforms fixtures, focused result paths and actionable messages.

### OW-007: Reasoning adapter and consistency checks
- **Priority:** P0 · **Labels:** ontology, reasoning
- Add pluggable reasoners and documented profiles; detect inconsistent or unsatisfiable models where supported.
- **Acceptance:** tests for subclass inference, domain/range, disjointness and profile-specific limits.

### OW-008: Ontology versioning and semantic diffs
- **Priority:** P1 · **Labels:** ontology, versioning
- Diff classes, properties, axioms, annotations and imports; classify breaking and non-breaking changes.
- **Acceptance:** deterministic diff reports and tagged snapshots.

### OW-009: Ontology quality gates for CI
- **Priority:** P1 · **Labels:** quality, developer-experience
- Gate releases on parse, profile, SHACL, reasoning and competency regressions.
- **Acceptance:** CLI exit codes and machine-readable reports.

## M2 — Discovery, modeling and reuse

### OW-010: Competency-question specification and execution
- **Priority:** P0 · **Labels:** ontology, evaluation
- Model questions with input bindings, expected result shape, test data and priority.
- Compile and execute supported questions against a graph; distinguish unsupported from failing.
- **Acceptance:** coverage is based on executed tests, not keyword overlap.

### OW-011: Domain terminology and concept discovery
- **Priority:** P1 · **Labels:** ontology, NLP
- Extract term candidates, aliases, definitions, sources and competing senses from provided corpora.
- **Acceptance:** candidates remain proposals until reviewed; every candidate links to evidence.

### OW-012: Ontology modeling decision assistant
- **Priority:** P1 · **Labels:** ontology, LLM
- Recommend class/property/event/reification patterns and expose assumptions and alternatives.
- **Acceptance:** proposals include rationale, evidence, confidence and unresolved questions; no automatic authoritative writes.

### OW-013: Ontology alignment and mapping engine
- **Priority:** P1 · **Labels:** ontology, interoperability
- Support exact, equivalent, close, broad, narrow and related mappings; use OAEI benchmarks.
- **Acceptance:** mapping precision/recall measured on pinned datasets and mappings are reviewable.

### OW-014: Ontology patterns and modularity
- **Priority:** P1 · **Labels:** ontology, architecture
- Provide reusable patterns for time, events, roles, part-whole, measurements, provenance, decisions and obligations.
- **Acceptance:** each pattern has examples, competency questions and validation shapes.

## M3 — Ontology-to-LLM semantic interface

### OW-015: Semantic capsule compiler
- **Priority:** P0 · **Labels:** LLM, retrieval, ontology
- Create bounded schema context with definitions, inheritance, domains/ranges, restrictions, examples and forbidden/unknown terms.
- **Acceptance:** deterministic capsule selection, token-budget tests and traceable included terms.

### OW-016: Entity resolution and identifier linking
- **Priority:** P0 · **Labels:** entity-resolution, NLP
- Separate candidate generation from identity decisions; support aliases, ambiguity sets and human adjudication.
- **Acceptance:** precision/recall tests, no silent merges, reversible merge/split history.

### OW-017: Typed semantic intermediate representation
- **Priority:** P0 · **Labels:** query, LLM
- Define provider-independent query plans, typed filters, temporal operators, aggregation and result contracts.
- **Acceptance:** invalid classes, properties, ranges and operators fail before execution.

### OW-018: Safe query compiler and backend adapters
- **Priority:** P0 · **Labels:** query, security
- Compile typed plans into constrained SPARQL/SQL/Cypher adapters; parameterize literals and enforce limits/timeouts.
- **Acceptance:** injection tests, schema conformance tests and equivalent-query fixtures.

### OW-019: Query planning and clarification workflow
- **Priority:** P1 · **Labels:** LLM, UX, query
- Add optional model-assisted intent parsing, ambiguity detection and clarification questions.
- **Acceptance:** the system abstains or asks clarification when semantic interpretation is underdetermined.

### OW-020: Answer and evidence verifier
- **Priority:** P1 · **Labels:** LLM, evaluation
- Check answer claims against query results, source evidence, temporal scope and permission scope.
- **Acceptance:** unsupported claims are rejected or explicitly marked; citations resolve to evidence spans.

## M4 — Context and temporal knowledge

### OW-021: Connector SDK and incremental ingestion
- **Priority:** P1 · **Labels:** ingestion, connectors
- Define connector protocol, checkpoints, retries, backpressure and idempotent source updates.
- **Acceptance:** replaying the same event does not duplicate records; updates and deletions are observable.

### OW-022: Bitemporal assertion lifecycle
- **Priority:** P0 · **Labels:** temporal, core
- Add valid-time and recorded-time queries, supersession, retraction and conflict states.
- **Acceptance:** point-in-time tests distinguish what was true from what the system knew at a given time.

### OW-023: Evidence and provenance graph
- **Priority:** P0 · **Labels:** provenance, core
- Support multi-source evidence, quoted spans, source version, extraction activity and agent attribution.
- **Acceptance:** every derived assertion resolves to evidence or is explicitly marked unsupported.

### OW-024: Context and decision memory model
- **Priority:** P1 · **Labels:** context, decisions
- Represent goals, alternatives, rationale, constraints, commitments, owners, outcomes and lessons learned.
- **Acceptance:** decision histories can be queried by actor, time, project, status and outcome.

### OW-025: Conflict adjudication and knowledge repair
- **Priority:** P1 · **Labels:** quality, context
- Detect temporal, source and semantic conflicts; provide review queues and resolution history.
- **Acceptance:** distinguish temporal change from contradictory claims; no destructive overwrite.

## M5 — Retrieval and insight intelligence

### OW-026: Adaptive retrieval planner
- **Priority:** P1 · **Labels:** retrieval, performance
- Route among exact lookup, lexical, vector, graph, SQL and ontology reasoning according to query needs.
- **Acceptance:** evaluated against single-strategy baselines; planner explains selected strategy.

### OW-027: Context compiler with budget and dependency expansion
- **Priority:** P0 · **Labels:** context, retrieval
- Compile minimal sufficient context, preserve citations and expand dependencies within hop/cost limits.
- **Acceptance:** token-budget compliance and evidence recall tests.

### OW-028: Incremental graph/index updates and cache invalidation
- **Priority:** P1 · **Labels:** performance, indexing
- Update only affected entities, embeddings, summaries and semantic capsules.
- **Acceptance:** replay, stale-cache and partial-failure tests; benchmark update amplification.

### OW-029: Insight and pattern detection framework
- **Priority:** P1 · **Labels:** insights, analytics
- Add repeated patterns, anomalies, gaps, dependency risks and hypothesis tracking.
- **Acceptance:** every insight carries supporting evidence, time window, uncertainty and review status.

### OW-030: Causal and decision analysis with guardrails
- **Priority:** P2 · **Labels:** research, insights
- Explore causal graphs and counterfactual analysis only where assumptions/data support them.
- **Acceptance:** correlation is never labelled causation without a declared identification strategy and evidence.

## M6 — Governance and operations

### OW-031: Identity-aware policy enforcement
- **Priority:** P0 · **Labels:** security, governance
- Integrate authenticated principals and policy decisions; propagate policies to derived assertions, context and caches.
- **Acceptance:** red-team tests demonstrate no cross-tenant or unauthorized derived-data leakage.

### OW-032: Retention, deletion and lineage propagation
- **Priority:** P1 · **Labels:** governance, privacy
- Delete or tombstone source data and all affected derived artifacts according to policy.
- **Acceptance:** deletion lineage report and tests for vectors, caches, summaries and graph projections.

### OW-033: Observability and cost accounting
- **Priority:** P1 · **Labels:** observability, operations
- Instrument ingestion stages, LLM calls, token use, query plans, cache hits and retrieval latency.
- **Acceptance:** OpenTelemetry spans and reproducible cost/latency dashboards.

### OW-034: Distributed production storage backend
- **Priority:** P1 · **Labels:** storage, scale
- Add PostgreSQL transactional storage and graph/vector adapters with consistency contracts.
- **Acceptance:** shared adapter test suite and recovery/backup documentation.

## M7 — Evaluation, release and adoption

### OW-035: End-to-end benchmark suite
- **Priority:** P0 · **Labels:** benchmark, evaluation
- Evaluate ontology correctness, semantic query accuracy, context fidelity, evidence recall, latency and cost.
- **Acceptance:** pinned datasets/models, reproducible reports and regression thresholds.

### OW-036: Security, reliability and adversarial evaluation
- **Priority:** P0 · **Labels:** security, evaluation
- Test prompt injection, malicious documents, malformed ontology inputs, query abuse, tenant escape and data deletion.
- **Acceptance:** critical findings block release; threat model documented.

### OW-037: Documentation, tutorials and reference deployments
- **Priority:** P1 · **Labels:** docs, developer-experience
- Publish ontology tutorial, context capture tutorial, LLM integration tutorial and deployment guides.
- **Acceptance:** examples run in CI from a clean installation.

### OW-038: Versioned alpha and stable release process
- **Priority:** P1 · **Labels:** release, packaging
- Automate build, SBOM/provenance, test, GitHub Release and PyPI Trusted Publishing.
- **Acceptance:** clean-install verification for wheel and sdist; release checks pass without stored PyPI token.

## Suggested labels

`priority:P0`, `priority:P1`, `priority:P2`, `area:ontology`, `area:context`, `area:retrieval`, `area:LLM`, `area:security`, `area:storage`, `type:research`, `type:feature`, `type:bug`, `type:benchmark`, `good-first-issue`.

## Release gates

- **0.1.x:** ontology authoring, source/event storage, evidence-linked assertions, lexical context compiler, semantic capsule and typed RDF query plan.
- **0.2.x:** competency-question execution, bitemporal lifecycle, stronger SHACL/reasoning adapters and ontology diffs.
- **0.3.x:** model-assisted semantic query planning with abstention, result verification and benchmark harness.
- **0.4.x:** adaptive retrieval, connector SDK, incremental updates and first production storage adapter.
- **1.0.0:** documented OWL profile support, stable data contracts, security review, reproducible evaluation and migration guarantees.
