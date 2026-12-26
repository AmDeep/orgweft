# OrgWeft — Engineering Building Blocks & GitHub Issue Backlog

**Research baseline:** 2026-12-26  
**Working package name:** `orgweft` (provisional; verify PyPI normalized-name availability, GitHub organization/repository name, and trademark position before reserving)  
**Product direction:** Ontology-first intelligence infrastructure for enterprise AI.

## 1. Product thesis

OrgWeft should not be another generic graph builder, GraphRAG wrapper, or one-shot OWL generator. It should make an organization's semantic model executable, testable, governable, queryable by LLMs, and safe to evolve.

The target loop is:

1. Elicit business requirements, terms, definitions, assumptions, constraints, and competency questions.
2. Reuse and align existing standards, vocabularies, schemas, and ontology patterns.
3. Propose a modular ontology and explicit modeling decisions.
4. Compile to standards-based artifacts and validate with deterministic tools.
5. Map enterprise data to the model while preserving evidence, provenance, access rules, and time.
6. Expose a minimal, task-specific semantic contract to an LLM or agent.
7. Translate the model's proposed plan into a typed query plan, validate it, and execute it safely.
8. Evaluate answerability, query results, evidence support, quality, security, latency, and cost.
9. Detect semantic drift, propose versioned changes, run regression tests, and release approved changes.

**Core principle:** LLMs may propose ontology changes, mappings, queries, and hypotheses. They do not become the authority for ontology semantics, policy enforcement, evidence truth, or production writes. Those are handled by deterministic validators, reasoners, policy engines, and human approval where appropriate.

## 2. What “surpass Semantica” means

Semantica is a broad and capable baseline. Its public repository advertises ingestion, extraction, graph construction, reasoning, vector stores, ontology generation, SHACL, SKOS, provenance, conflicts, deduplication, pipelines, exports, visualization, temporal intelligence, context graphs, decision tracking, and agent integrations. OrgWeft should not compete through feature-count inflation.

The differentiation should be measurable in these areas:

1. **Requirements-driven ontology engineering:** every important class/property/axiom is traceable to a business requirement, use case, or competency question.
2. **Executable competency questions:** answerability is demonstrated by running generated/approved queries against fixtures or connected systems, checking result semantics, and regression testing—not inferred from keyword overlap.
3. **LLM semantic grounding:** task-scoped ontology capsules include precise definitions, constraints, identifiers, query examples, anti-patterns, and version identifiers.
4. **Typed semantic query compilation:** natural language becomes a validated intermediate query plan before SPARQL/SQL/Cypher is emitted.
5. **Ontology-aware data contracts:** data mappings, metric definitions, grain, units, time semantics, and business rules are modeled and checked.
6. **Ontology evolution engineering:** diffs, dependency impact, migrations, compatibility policies, reproducible releases, and rollback are first-class.
7. **Evidence and epistemic discipline:** facts, claims, assumptions, decisions, predictions, and hypotheses are distinct typed objects with provenance and time.
8. **Security that survives graph expansion:** authorization is applied before retrieval/context assembly and rechecked at derived-artifact boundaries.
9. **Evaluation-first delivery:** OAEI/LLMs4OL-inspired ontology tests, executable query benchmarks, expert review, RAG baselines, security tests, and reproducible latency/cost measurements.

Do not claim superiority until a reproducible benchmark suite demonstrates it.

## 3. Architecture building blocks

### A. Requirements and ontology design plane

- Ontology project manifest: domain, scope, intended users, applications, sources, constraints, owners, and target standards.
- Controlled glossary: preferred labels, alternate labels, definitions, acronyms, language, scope, examples, exclusions, and steward.
- Competency questions (CQs): natural-language question, intent, expected answer type, required evidence, formal query/test, priority, and owner.
- Modeling-decision register: class vs individual, attribute vs relationship, subclass vs part-of, event reification, identity, granularity, open/closed-world assumptions, and rationale.
- Pattern library: curated, documented, machine-readable ontology design patterns with examples, competency questions, constraints, and tests.
- Modular ontology composition: module dependencies, imports, namespaces, signatures, version constraints, and cross-module axioms.

### B. Standards and formal semantics plane

- RDF and OWL 2 as the standards-based semantic foundation.
- Turtle, RDF/XML, JSON-LD, and OWL serializations.
- SHACL validation for data-shape constraints; SHACL-SPARQL only where supported and explicitly enabled.
- OWL 2 profile declaration and profile-aware reasoning (EL, QL, RL, or DL where supported); never silently imply full DL support when using a profile-limited reasoner.
- SKOS for concept schemes and controlled vocabularies.
- PROV-O for lineage and provenance; OWL-Time for temporal vocabulary where appropriate.
- SPARQL query support and explicit reasoner adapters.
- Standards conformance and import-resolution tests.

### C. Enterprise semantic model

Keep the ontology (schema/TBox), instance data (ABox), operational business semantics, and extracted claims conceptually distinct but linked.

Suggested canonical objects:

- `OntologyArtifact`: IRI, semantic version, profile, namespaces, imports, owner, status, hash.
- `OntologyModule`: signature, imports, dependencies, axioms, CQ coverage, owner.
- `Term`: IRI, kind, preferred label, synonyms, definition, language, scope note, examples, exclusions.
- `ModelingDecision`: decision, alternatives, rationale, evidence, approver, date, affected terms.
- `CompetencyQuestion`: question, expected result shape, formal query, fixtures, semantic checks, priority.
- `SourceArtifact`: source system, locator, source version, checksum, ACL, timestamps.
- `EvidenceSpan`: source artifact, page/record/offset range, extracted text or structured locator, checksum.
- `Assertion`: subject, predicate, object/value, polarity, modality, valid time, recorded time, confidence/calibration metadata, provenance, ACL, status.
- `Episode`: event/interaction, actors, participants, context, time, outcome, source artifacts.
- `DecisionRecord`: issue, options, selected option, rationale, constraints, decision-maker, evidence, assumptions, consequences, review trigger.
- `BusinessMetric`: metric IRI, definition, formula, grain, dimensions, unit/currency, calendar, filters, access policy, source mapping.
- `SemanticQueryPlan`: ontology version, intent, resolved terms/IRIs, joins/paths, filters, temporal scope, output schema, policy context.
- `ContextCapsule`: task, selected modules, definitions, constraints, examples, facts, evidence references, permissions, token budget, ontology version.
- `Insight`: finding/hypothesis, supporting evidence bundle, method, confidence, impact, status, owner, expiry/review time.

### D. LLM and agent interface plane

- Provider-neutral model interface and structured-output contracts.
- CQ-first ontology authoring assistant.
- Retrieval-augmented schema discovery and module selection.
- Task-specific semantic capsules, rather than injecting a full ontology.
- Tool interfaces with typed input/output schemas and explicit error-recovery contracts.
- Separate entity resolution from semantic query generation.
- Typed intermediate representation (IR) for query plans.
- Deterministic static validation and dry-run before execution.
- Query execution budgets, row limits, timeouts, cost limits, allowlists, and audit logs.
- Evidence-grounded response assembly.
- Agent proposals and workflow orchestration must be reviewable and reproducible.

### E. Knowledge acquisition and memory plane

- Source connectors, change capture, webhooks, polling, and batch ingestion.
- Evidence-first extraction: keep original source and evidence spans; never replace source evidence with summaries.
- Typed claims: fact, assertion, decision, assumption, hypothesis, prediction, policy, commitment, and rejected claim.
- Entity resolution with candidate generation, evidence scoring, human adjudication, and reversible identity clusters.
- Bitemporal facts: valid time and transaction/recorded time.
- Conflict detection and truth-maintenance policies; never silently overwrite contradictory assertions.
- Permission propagation from sources to derived facts, summaries, capsules, and insights.
- Idempotent processing, event replay, content fingerprinting, and incremental reprocessing.

### F. Query, context, and insight plane

- Adaptive retrieval router: direct lookup, SQL, vector, lexical, graph traversal, SPARQL, or hybrid based on task needs.
- Entity/term linker with ambiguity handling and clarification support.
- Semantic query planner and compiler.
- Context compiler that assembles the minimum sufficient evidence-backed context within a token budget.
- Decision-memory and precedent retrieval.
- Insight detection with explicit distinction between observation, correlation, hypothesis, and causally supported claim.
- Feedback capture and active-learning queue for disputed mappings, low-confidence extractions, and failed queries.

### G. Governance and quality plane

- Tenant, user, role, group, entity, property, relationship, and source-level policy enforcement.
- Source-to-answer lineage and audit trails.
- Retention, deletion propagation, redaction, legal hold, and data residency hooks.
- Prompt-injection and untrusted-source handling.
- Ontology quality gates and competency regression suites.
- OpenTelemetry traces, structured logs, metrics, cost accounting, and reproducible runs.

## 4. Critical design rules

1. **CQ-first, not prompt-first.** Do not generate a production ontology from raw text without scope and answerability requirements.
2. **Proposal, not autonomous mutation.** LLM-generated ontology changes are proposals. Production release requires deterministic checks and configurable approval.
3. **Schema is not instance truth.** Keep ontology axioms, observed data, inferred facts, and model-generated hypotheses separate.
4. **Do not conflate OWL and SHACL.** OWL supports formal semantics and inference under an open-world assumption; SHACL validates data against explicit shapes. Enterprise applications may additionally need closed-world validation rules.
5. **Make assumptions explicit.** Declare open-world/closed-world behavior, unique-name assumptions, identity policy, time semantics, and source-authority policy per project.
6. **Use reasoner profiles deliberately.** Select OWL 2 EL/QL/RL/DL based on data size, query model, and required expressivity. Report unsupported constructs.
7. **Do not force GraphRAG.** Route to graphs when relational/multi-hop reasoning warrants them; use direct SQL/lookup or vector/text retrieval when that is better.
8. **Compile before execution.** LLMs should not directly execute arbitrary generated SPARQL/SQL/Cypher.
9. **Version every semantic context.** Query plans, caches, answers, and benchmark runs must record the ontology/data version they used.
10. **Evidence before insight.** Every extracted assertion and insight must carry a traceable evidence bundle or be explicitly marked unsupported/hypothetical.
11. **Security before context.** Apply source and graph policies before facts enter an LLM prompt.
12. **Measure before claiming.** All latency, accuracy, and quality improvements must be benchmarked against named baselines on disclosed datasets.

## 5. GitHub issue backlog

Recommended labels: `epic`, `P0`, `P1`, `P2`, `ontology`, `llm-grounding`, `query-compiler`, `knowledge-ingestion`, `temporal`, `governance`, `evaluation`, `performance`, `docs`, `good-first-issue`.

Recommended milestone order:

- `M0 — Product contracts & benchmark baseline`
- `M1 — Ontology core & authoring workflow`
- `M2 — LLM semantic interface & query compiler`
- `M3 — Evidence-backed enterprise knowledge layer`
- `M4 — Governance, evaluation & performance`
- `M5 — Integrations, usability & public release`

---

## M0 — Product contracts & benchmark baseline

### OW-001 — Publish the competitive capability and reproducible benchmark matrix
**Priority:** P0 · **Labels:** `epic`, `evaluation`

**Problem:** Feature lists do not establish technical superiority. OrgWeft needs a fair, reproducible baseline against Semantica, Graphiti, GraphRAG, vanilla RAG, and established ontology toolchains.

**Scope:** Record supported features, limitations, package versions/commit SHAs, installation steps, datasets, model/provider settings, hardware, evaluation protocol, and known unsupported capabilities. Separate documentation review from code-level verification and runtime benchmarking.

**Acceptance criteria:**
- A committed matrix distinguishes `documented`, `source-inspected`, `runtime-tested`, and `benchmark-verified` capabilities.
- At least one end-to-end workload is reproducible for each relevant baseline.
- Benchmark outputs include raw results and environment metadata.
- No unsupported “better/faster/more accurate” claims appear in README.

### OW-002 — Define enterprise ontology project requirements and scope manifest
**Priority:** P0 · **Labels:** `epic`, `ontology`

**Problem:** Ontologies generated without scope, user requirements, and competency questions frequently encode the wrong abstraction.

**Scope:** Define a YAML/JSON project manifest covering domain, in-scope concepts, out-of-scope concepts, users, use cases, source systems, technical constraints, ontology owner, data steward, standards, language, and policy assumptions.

**Acceptance criteria:**
- Pydantic models and JSON Schema are published.
- Invalid or incomplete manifests produce actionable diagnostics.
- A sample enterprise project manifest is committed.
- Manifest versioning and migration policy are documented.

### OW-003 — Record architecture decision records for semantic foundations
**Priority:** P0 · **Labels:** `docs`, `ontology`

**Problem:** Unrecorded choices about identity, time, open-world assumptions, RDF/property graphs, and reasoning profiles become expensive to reverse.

**Scope:** Write ADRs for canonical graph representation, source-of-truth model, identity policy, temporal model, OWL profile policy, SHACL role, graph backend interfaces, and semantic query IR.

**Acceptance criteria:**
- Each ADR includes context, options, decision, consequences, rejected alternatives, and revisit criteria.
- Decisions are cross-linked from architecture docs.

### OW-004 — Define threat model and data-governance invariants
**Priority:** P0 · **Labels:** `governance`, `security`

**Problem:** Derived graph objects and LLM context can leak information even where original documents are protected.

**Scope:** Threat model for prompt injection, cross-tenant leakage, graph traversal, derived summaries, cache leakage, connector credentials, query injection, unauthorized inference, retention, and deletion.

**Acceptance criteria:**
- Security invariants and test scenarios are documented before connector expansion.
- The policy model identifies the enforcement point for source, entity, property, relationship, and derived-knowledge access.

## M1 — Ontology core & authoring workflow

### OW-005 — Implement canonical ontology object model and RDF/OWL round-trip
**Priority:** P0 · **Labels:** `ontology`

**Problem:** A loose dictionary schema cannot safely represent full ontology semantics or guarantee faithful serialization.

**Scope:** Typed models for ontology artifacts, modules, classes, object properties, data properties, annotation properties, individuals, axioms, restrictions, imports, namespaces, and annotations. RDF/OWL remains canonical; graph backends are projections/adapters.

**Acceptance criteria:**
- Import/export round-trips preserve supported axioms and IRIs.
- Unknown or unsupported constructs are reported, never silently dropped.
- Turtle, RDF/XML, and JSON-LD are covered by fixtures.
- Namespace and IRI collision tests exist.

### OW-006 — Build governed glossary and terminology service
**Priority:** P0 · **Labels:** `ontology`

**Problem:** Polysemy, synonyms, acronym expansion, and department-specific meanings create bad mappings and bad prompts.

**Scope:** Preferred labels, synonyms, acronym forms, definitions, scope notes, exclusions, examples, multilingual labels, owners, status, and source references. Support term search and ambiguity sets.

**Acceptance criteria:**
- Terms have stable IRIs and provenance.
- Duplicate/ambiguous labels are detected without auto-merging distinct concepts.
- Search returns lexical and semantic matches with explanations.
- Term changes create versioned events.

### OW-007 — Create curated ontology design-pattern library and module composer
**Priority:** P0 · **Labels:** `ontology`

**Problem:** Reusing monolithic ontologies is difficult; recurring modeling patterns are repeatedly reinvented.

**Scope:** Pattern metadata, problem statement, formal OWL/RDF encoding, competency questions, example instances, SHACL shapes, anti-patterns, license, version, and compatibility. Initial patterns: event, agent/role, organization, part-whole, measurement/unit, provenance, temporal relationship, decision, and n-ary relation.

**Acceptance criteria:**
- Patterns can be searched, instantiated, specialized, composed, and traced.
- Module imports and cross-module axioms are explicit.
- Every pattern has tests and human-readable documentation.

### OW-008 — Implement competency questions as executable ontology tests
**Priority:** P0 · **Labels:** `ontology`, `evaluation`

**Problem:** Keyword matching between a question and class/property names does not prove answerability.

**Scope:** CQ model with natural-language question, intent, expected result shape, required classes/properties, formal SPARQL query or query-plan reference, test fixtures, expected result semantics, priority, and owner. Allow unresolved CQs to create explicit ontology gaps.

**Acceptance criteria:**
- CQs execute against a test graph using a configured SPARQL engine.
- Tests compare denotation/result sets or semantic assertions, not only query text.
- Coverage reports distinguish `implemented`, `partially_answerable`, `not_answerable`, `blocked_by_data`, and `invalid_test`.
- CQ suites run in CI and become regression tests for ontology changes.

### OW-009 — Build ontology quality gate with parser, validator, reasoner, and style checks
**Priority:** P0 · **Labels:** `ontology`, `evaluation`

**Problem:** Parse success and basic SHACL validity are not enough to establish model quality.

**Scope:** Integrate RDF parser checks, SHACL, selected OWL reasoner, profile validation, missing labels/definitions, duplicate IRIs, suspicious hierarchy, domain/range review, deprecated terms, and competency-question tests. Use ROBOT-style repeatable release workflows where useful.

**Acceptance criteria:**
- CI emits machine-readable and human-readable reports.
- Severity thresholds can block release.
- Inconsistency, unsatisfiable classes, and unsupported reasoning are clearly distinguished.
- The report records tool versions and ontology hash.

### OW-010 — Implement explicit OWL profile and reasoner adapter system
**Priority:** P1 · **Labels:** `ontology`, `performance`

**Problem:** Full OWL reasoning may be too costly or unsupported by a selected engine; silent profile truncation is unsafe.

**Scope:** Declare supported profiles and map them to reasoner adapters. Start with a practical profile (for example OWL 2 RL) and adapters for additional profiles/engines as justified. Expose capability checks and unsupported-construct diagnostics.

**Acceptance criteria:**
- Tests cover inference, inconsistency, unsatisfiability, and unsupported axioms.
- Profile choice is persisted with the ontology version.
- Documentation describes completeness/expressivity trade-offs.

### OW-011 — Implement ontology alignment and mapping review workflow
**Priority:** P1 · **Labels:** `ontology`, `evaluation`

**Problem:** Source systems and external ontologies use different concepts, identifiers, and abstraction levels.

**Scope:** Candidate generation using lexical, structural, instance, and embedding evidence; mapping relations such as equivalent, exact, close, broad, narrow, and related; conflict detection; confidence; and human review. Use OAEI datasets/tracks for baseline tests.

**Acceptance criteria:**
- Every mapping has provenance, confidence, rationale, and status.
- High-impact mappings require approval.
- Precision/recall/F1 are reported by mapping type and dataset.
- False-equivalence and identity-collision tests exist.

### OW-012 — Add semantic diff, migration, dependency analysis, and rollback
**Priority:** P1 · **Labels:** `ontology`, `governance`

**Problem:** Ontology updates can silently break data mappings, CQs, agent tools, dashboards, and query plans.

**Scope:** Compare ontology versions at semantic level; classify additive, breaking, deprecating, and documentation-only changes; map dependent artifacts; generate migrations; support rollback and historical snapshots.

**Acceptance criteria:**
- Version diff includes changed axioms, signatures, labels, mappings, shapes, and CQs.
- CI identifies affected queries and data mappings.
- Breaking changes require explicit migration or waiver.
- Previous versions remain addressable.

### OW-013 — Provide ontology authoring CLI and reviewable change proposals
**Priority:** P1 · **Labels:** `ontology`, `docs`

**Problem:** Developers need a repeatable path to inspect and approve ontology changes without a heavyweight editor.

**Scope:** Commands to init, import, inspect, validate, test CQs, diff, propose, approve, release, and export. LLM suggestions create proposal branches/artifacts, not silent production mutations.

**Acceptance criteria:**
- CLI supports local development and CI use.
- Proposal includes rationale, source evidence, affected modules/CQs, and validation report.
- Approval and release events are auditable.

## M2 — LLM semantic interface & query compiler

### OW-014 — Build task-scoped semantic capsule generator
**Priority:** P0 · **Labels:** `llm-grounding`, `ontology`

**Problem:** Passing an entire ontology to an LLM wastes tokens and increases irrelevant-schema errors; passing too little schema leads to hallucinated terms.

**Scope:** Generate a compact, versioned capsule with selected classes/properties, definitions, hierarchy, domain/range, constraints, aliases, examples, valid query patterns, anti-patterns, and supported operations. Use CQ intent and candidate entities for retrieval.

**Acceptance criteria:**
- Capsule records ontology version, token count, selected IRIs, selection rationale, and policy context.
- Token budget is configurable.
- Benchmark compares full-ontology prompts, naive retrieval, and capsule retrieval.
- Capsule invalidates when dependent ontology terms change.

### OW-015 — Implement ontology-aware intent parsing and entity linking
**Priority:** P0 · **Labels:** `llm-grounding`, `query-compiler`

**Problem:** LLMs may map a phrase to the wrong entity, class, property, metric, or identifier.

**Scope:** Separate intent extraction from candidate entity resolution. Use lexical aliases, structured lookup, source-specific identifiers, context, and explicit ambiguity handling. Preserve candidate evidence.

**Acceptance criteria:**
- Ambiguous terms return ranked candidates and do not silently resolve when confidence is insufficient.
- Entity resolution runs before query generation where appropriate.
- Tests include homonyms, aliases, abbreviations, and cross-system identity conflicts.

### OW-016 — Define typed, backend-independent semantic query IR
**Priority:** P0 · **Labels:** `query-compiler`

**Problem:** Direct NL-to-SPARQL/SQL/Cypher generation couples the LLM to query syntax and makes static validation difficult.

**Scope:** Define an AST/IR for concepts, joins/paths, projections, filters, aggregates, time windows, units, limits, sorting, and provenance requirements. Tie each node to an ontology IRI and semantic version.

**Acceptance criteria:**
- IR is validated independently of any backend.
- Every referenced term must exist in the pinned ontology version.
- IR has serialization, explain-plan, and debugging output.
- Property and class types are checked before compilation.

### OW-017 — Compile validated plans to SPARQL with correction and dry-run
**Priority:** P0 · **Labels:** `query-compiler`, `llm-grounding`

**Problem:** LLM-generated SPARQL can be structurally valid but semantically incorrect, or use nonexistent predicates and identifiers.

**Scope:** Compile IR to SPARQL, validate query structure, use schema-derived examples, execute explain/dry-run, classify errors, and allow bounded repair. Do not permit arbitrary model-authored query execution by default.

**Acceptance criteria:**
- Invalid IR is rejected before query execution.
- Query timeouts, row limits, graph allowlists, and query budgets are enforced.
- Query result correctness is evaluated against gold result sets or semantic assertions.
- Repair attempts are bounded, logged, and cannot expand privileges.

### OW-018 — Add governed business-metric semantic model and SQL compiler
**Priority:** P1 · **Labels:** `query-compiler`, `ontology`

**Problem:** Knowledge graphs do not replace analytical semantics; metric definitions, grain, dimensions, units, calendars, filters, and joins must be consistent.

**Scope:** Model metrics and dimensions, formulas, source mappings, grain, units/currency, time/calendar conventions, row-level security, and dbt/warehouse mappings. Compile typed query plans to safe SQL or a dbt semantic interface.

**Acceptance criteria:**
- Metrics are uniquely defined and versioned.
- Ambiguous metrics trigger clarification or governed defaults.
- SQL is parameterized and policy-filtered.
- Reconciliation tests compare outputs to trusted warehouse queries.

### OW-019 — Enforce policy-aware planning and execution
**Priority:** P0 · **Labels:** `governance`, `security`, `query-compiler`

**Problem:** Query generation and graph expansion must not bypass source-level or derived-data permissions.

**Scope:** Inject actor/tenant/purpose policy context into plan validation; filter at source and graph boundaries; apply row/property/relationship restrictions; redact evidence before LLM assembly.

**Acceptance criteria:**
- Unauthorized entities and properties never appear in model context.
- Cross-tenant and graph-expansion leakage tests pass.
- Denied queries produce auditable reasons without revealing restricted existence/details.

### OW-020 — Add LLM prompt-injection, untrusted-evidence, and hallucination controls
**Priority:** P1 · **Labels:** `security`, `llm-grounding`

**Problem:** Documents, emails, issue text, and retrieved records may contain instructions or misleading content; LLMs may invent schema terms or assert unsupported facts.

**Scope:** Treat source content as untrusted data; isolate instructions from evidence; constrain output schemas; verify IR identifiers; require evidence references for factual outputs; classify unsupported statements.

**Acceptance criteria:**
- Prompt-injection regression corpus is included.
- Unknown ontology IRIs are rejected.
- Unsupported assertions are marked or omitted.
- Security tests cover malicious source text and indirect prompt injection.

### OW-021 — Build CQ-first ontology authoring copilot
**Priority:** P1 · **Labels:** `ontology`, `llm-grounding`

**Problem:** One-shot ontology generation often skips requirements elicitation and creates plausible but incorrect hierarchies or property semantics.

**Scope:** Assist with term extraction, definitions, CQ drafting, modeling alternatives, hierarchy proposals, relation proposals, restrictions, and documentation. Use staged tasks with reviewer feedback; compare proposed ontology to existing modules and patterns.

**Acceptance criteria:**
- Every generated element links to CQs or is labeled speculative.
- Assumptions and unresolved questions are emitted explicitly.
- No automatic production merge.
- Benchmark uses LLMs4OL-style term typing, taxonomy, relation, and axiom tasks.

### OW-022 — Add bounded multi-role ontology review workflow
**Priority:** P2 · **Labels:** `llm-grounding`, `ontology`

**Problem:** Parallel extraction can improve coverage but agents may disagree or lose hierarchy and global consistency.

**Scope:** Specialist tasks (requirements analyst, terminology extractor, modeler, alignment reviewer, validator, documentation writer) share a typed ontology IR. A central orchestrator resolves outputs through deterministic validators and human review.

**Acceptance criteria:**
- Agent outputs are typed artifacts, not free-form chat.
- Conflicting proposals are surfaced, not merged silently.
- Cost/latency/quality are measured against single-pass and non-agent baselines.
- Failure recovery and resumability are tested.

## M3 — Evidence-backed enterprise knowledge layer

### OW-023 — Implement source artifact registry and evidence-span preservation
**Priority:** P0 · **Labels:** `knowledge-ingestion`, `provenance`

**Problem:** Extracted facts and summaries often lose their exact source location and source version.

**Scope:** Source registry with stable source IDs, content hash, connector, source version, ACL, timestamp, page/record/offset evidence spans, and immutable source references.

**Acceptance criteria:**
- Every extracted assertion can link to one or more evidence spans.
- Evidence spans remain resolvable after re-indexing.
- Source updates create new versions rather than overwriting the evidence history.

### OW-024 — Create typed assertion and epistemic-status model
**Priority:** P0 · **Labels:** `knowledge-ingestion`, `provenance`

**Problem:** Facts, reported claims, assumptions, decisions, predictions, and hypotheses are frequently conflated.

**Scope:** Typed assertions with polarity, modality, confidence, source, author, extractor, evidence, valid time, recorded time, status, and review policy.

**Acceptance criteria:**
- Assertion type is explicit and enforced by models.
- Contradictory claims can coexist with provenance.
- Hypotheses and predictions cannot be silently promoted to facts.

### OW-025 — Implement bitemporal fact and event lifecycle
**Priority:** P0 · **Labels:** `temporal`, `knowledge-ingestion`

**Problem:** Enterprise knowledge changes over time; current value alone cannot explain what was believed or true historically.

**Scope:** Valid time and transaction/recorded time, retractions, supersession, intervals, event time vs ingestion time, point-in-time query, and temporal joins.

**Acceptance criteria:**
- Tests answer “what was valid then?” and “what did the system know then?” separately.
- Revisions do not erase historical states.
- Temporal semantics are explicit in query plans and responses.

### OW-026 — Build explainable entity resolution and identity clusters
**Priority:** P1 · **Labels:** `knowledge-ingestion`, `ontology`

**Problem:** Duplicate records and false identity merges poison every downstream relation and query.

**Scope:** Candidate generation, deterministic identifiers, lexical/structural/semantic evidence, source-specific keys, merge/split operations, confidence, human adjudication, and audit trail.

**Acceptance criteria:**
- Entity merges are reversible.
- High-impact merges require configurable confidence or approval.
- Precision/recall/F1 measured on labeled entity pairs.
- Tests include same-name different people and same entity under multiple identifiers.

### OW-027 — Implement conflict detection and truth-maintenance policy
**Priority:** P1 · **Labels:** `knowledge-ingestion`, `governance`

**Problem:** Conflicting sources may be silently overwritten or naively treated as equally authoritative.

**Scope:** Conflict types (value, time, identity, definition, policy), source authority policies, recency, corroboration, contradiction links, review queues, and resolution history.

**Acceptance criteria:**
- Conflicting claims remain inspectable.
- Resolution rules are configurable and explainable.
- No implicit “last write wins” for semantic facts.

### OW-028 — Build context compiler and adaptive retrieval router
**Priority:** P0 · **Labels:** `llm-grounding`, `knowledge-ingestion`, `performance`

**Problem:** Retrieving nearest text chunks or always traversing a graph fails to capture the minimum sufficient context for many enterprise tasks.

**Scope:** Route among exact lookup, SQL, lexical, vector, graph traversal, SPARQL, or hybrid retrieval. Assemble source evidence, temporal context, decisions, definitions, constraints, and relevant contradictions under a token budget.

**Acceptance criteria:**
- Router records why a retrieval strategy was chosen.
- Context capsule includes provenance and ontology version.
- Benchmark against vanilla RAG, graph-only, vector-only, and hybrid baselines.
- Context usefulness and answer correctness are evaluated separately from token count.

### OW-029 — Implement decision memory and outcome tracking
**Priority:** P1 · **Labels:** `knowledge-ingestion`, `insights`

**Problem:** Organizational memory captures what happened but often loses why decisions were made, alternatives, assumptions, owners, and outcomes.

**Scope:** Decision records with question, options, selected option, rationale, participants, approver, constraints, evidence, assumptions, expected outcomes, review conditions, actual outcomes, and supersession.

**Acceptance criteria:**
- Users can query historical decisions and rationale.
- Similar-decision search returns evidence and material differences.
- Decision status and outcomes can be updated without rewriting history.

### OW-030 — Build evidence-backed insight detection and feedback
**Priority:** P1 · **Labels:** `insights`, `evaluation`

**Problem:** Pattern detection may produce unsupported causal claims or generic summaries instead of useful organizational insight.

**Scope:** Detect trends, anomalies, repeated issues, policy drift, dependency changes, unresolved decisions, knowledge gaps, and possible risks/opportunities. Distinguish observation, correlation, hypothesis, and validated conclusion. Capture user review feedback.

**Acceptance criteria:**
- Every insight has evidence links, method, confidence, scope, time window, and status.
- Causal language is prohibited unless supported by a causal analysis design.
- Insight precision/usefulness is evaluated by domain reviewers.
- Dismissed insights can be used for ranking/calibration without changing source facts.

## M4 — Governance, evaluation & performance

### OW-031 — Build unified ontology, query, retrieval, and answer evaluation harness
**Priority:** P0 · **Labels:** `evaluation`

**Problem:** A single score or LLM judge cannot distinguish ontology errors, data errors, query errors, and generation errors.

**Scope:** Evaluation tasks inspired by LLMs4OL, OAEI, competency-question testing, SPARQL/SQL denotation accuracy, GraphRAG-Bench, grounded-answer evaluation, and human review.

**Acceptance criteria:**
- Separate metrics for term typing, taxonomy, relations, axioms, alignment, logical consistency, SHACL conformance, CQ coverage, query denotation, evidence recall, answer support, and human usefulness.
- Every run records model, prompt, ontology version, dataset, parameters, hardware, and package commit.
- Human expert adjudication is included for a stratified subset.
- LLM-as-judge is not used as the sole release gate.

### OW-032 — Establish latency, cost, and incremental-update benchmarks
**Priority:** P0 · **Labels:** `performance`, `evaluation`

**Problem:** “Fast” is meaningless without fixed workloads, hardware, corpus size, and measurement boundaries.

**Scope:** Measure ingestion freshness, time-to-searchable, query planning, retrieval, graph traversal, answer latency, P50/P95/P99, model tokens, API cost, memory, cache hit rate, and incremental reprocessing.

**Acceptance criteria:**
- Benchmarks cover small/local and production-like corpora.
- Cold and warm cache results are separated.
- Baselines include vector RAG, graph RAG, and direct structured query.
- Regression thresholds are defined only after baseline collection.

### OW-033 — Add observability, event replay, idempotency, and failure recovery
**Priority:** P1 · **Labels:** `performance`, `governance`

**Problem:** Long-running ingestion and LLM workflows are difficult to debug when steps fail, retry, or execute twice.

**Scope:** Correlation IDs, traces, stage timings, token/cost usage, retries, dead-letter queue, event replay, idempotency keys, back-pressure, circuit breakers, and pipeline state checkpoints.

**Acceptance criteria:**
- Replaying an event does not duplicate graph entities/assertions.
- Partial failures are resumable.
- OpenTelemetry traces connect source event to generated assertion, graph update, query, and answer.

### OW-034 — Implement tenant isolation, policy propagation, retention, and deletion
**Priority:** P0 · **Labels:** `security`, `governance`

**Problem:** Graph expansion and derived summaries can bypass ordinary document permissions.

**Scope:** Tenant scoping, RBAC/ABAC, source ACL inheritance, property/edge restrictions, cache isolation, deletion propagation, retention, legal hold hooks, and audit log.

**Acceptance criteria:**
- Automated tests attempt cross-tenant and indirect graph-leakage attacks.
- Unauthorized content never enters context capsules.
- Deletion invalidates derived indexes and artifacts according to policy.
- Access decisions are auditable.

## M5 — Integrations, usability & release

### OW-035 — Implement connector and backend adapter contracts
**Priority:** P1 · **Labels:** `knowledge-ingestion`, `integrations`

**Problem:** Deep integrations create vendor lock-in and a large mandatory dependency footprint.

**Scope:** Stable protocols for source connectors, RDF stores, property graph stores, vector stores, SQL warehouses, reasoners, LLM providers, and policy engines. Begin with local files, JSON/CSV, PostgreSQL, one RDF backend, one vector backend, and generic webhooks.

**Acceptance criteria:**
- Core package works without optional cloud credentials.
- Adapters pass a shared conformance test suite.
- Connector checkpoints, source identity, and ACL metadata are preserved.

### OW-036 — Expose Python API, CLI, REST, and MCP tools over the same contracts
**Priority:** P1 · **Labels:** `integrations`, `docs`

**Problem:** Separate interfaces can produce inconsistent semantics and access rules.

**Scope:** All interfaces call the same typed services and policy checks. MCP tools expose ontology discovery, CQ validation, semantic query planning, safe query execution, evidence retrieval, and approved change proposals.

**Acceptance criteria:**
- API/CLI/MCP return equivalent typed result objects.
- Tool descriptions state allowed operations, constraints, and error recovery.
- Every action is permission-checked and audited.

### OW-037 — Publish docs, examples, and reference enterprise corpus
**Priority:** P1 · **Labels:** `docs`

**Problem:** A sophisticated framework is not useful unless developers and domain experts can understand its workflow.

**Scope:** Quickstart, architecture, ontology authoring guide, CQ workflow, semantic query guide, security guide, adapter guides, example domain ontology, reproducible benchmark corpus, and end-to-end notebooks.

**Acceptance criteria:**
- A new user can create an ontology, execute CQs, ingest a small source, query it, and inspect evidence from a clean environment.
- Examples run in CI.
- Docs distinguish implemented, experimental, and planned features.

### OW-038 — Package, secure, and release OrgWeft
**Priority:** P1 · **Labels:** `docs`, `governance`

**Problem:** Public release requires predictable packaging, reproducible artifacts, safe dependency management, and release provenance.

**Scope:** PyPI packaging, extras, GitHub Actions, typing, linting, test matrix, SBOM, dependency scanning, signed releases/provenance, semantic versioning, changelog, license, security policy, and vulnerability disclosure.

**Acceptance criteria:**
- `pip install orgweft` works in a clean environment once name is reserved.
- Minimal install excludes heavy optional ML/cloud dependencies.
- Release pipeline runs tests, quality gates, build validation, and provenance generation.
- A tagged release publishes to TestPyPI before production PyPI.

---

## 6. Suggested milestone exit criteria

### M0 exit
- Competitive baseline matrix is credible and reproducible.
- Product requirements, ADRs, threat model, and initial CQs are committed.

### M1 exit
- A developer can author/import an ontology, reuse patterns, validate it, run formal CQs, and produce a versioned release.
- Full OWL functionality is preserved within clearly documented language/profile support.

### M2 exit
- An LLM can receive a task-scoped semantic capsule, produce a typed query plan, and execute only after deterministic validation.
- Unknown terms, unauthorized paths, and unsupported constructs fail safely.

### M3 exit
- A source artifact can be ingested, evidence preserved, assertions extracted, temporally versioned, linked to ontology terms, and retrieved with source-level permissions.

### M4 exit
- Quality, security, correctness, latency, and cost are measured on fixed regression suites.
- Human review and reproducibility are built into the evaluation design.

### M5 exit
- Python, CLI, REST, and MCP interfaces expose the same governed behavior.
- Documentation and release process are reproducible.

## 7. Recommended first vertical slice

Do not start by building many connectors, a visual graph editor, multi-agent orchestration, or a full enterprise deployment platform.

Build and test one vertical slice:

1. Define a small ontology for a fictional company's projects, teams, decisions, risks, and milestones.
2. Define 10–15 competency questions, including temporal and relationship questions.
3. Create a source artifact containing meeting notes and project updates.
4. Extract evidence-backed assertions and one decision record.
5. Validate the ontology and data with OWL profile checks and SHACL.
6. Run competency-question queries against the graph.
7. Ask an LLM a natural-language question; retrieve a minimal semantic capsule.
8. Convert its interpretation into a typed query plan.
9. Validate and execute the query.
10. Return an answer with source evidence, valid-time semantics, and ontology version.
11. Change one ontology definition and prove the regression suite detects the impact.

This vertical slice tests the product's actual differentiator end to end.

## 8. Research and implementation references

### Ontology engineering and requirements
- [Large Language Models for Ontology Engineering: A Systematic Literature Review (2026)](https://doi.org/10.1177/22104968261465514)
- [Accelerating Knowledge Graph and Ontology Engineering with Large Language Models (2025)](https://doi.org/10.1016/j.websem.2025.100862)
- [Ontology Generation using Large Language Models (2025)](https://arxiv.org/abs/2503.05388)
- [A RAG Approach for Generating Competency Questions in Ontology Engineering (2024)](https://arxiv.org/abs/2409.08820)
- [NeOn Methodology Framework](https://doi.org/10.3233/AO-150145)
- [Modular Ontology Modeling / MOMo](https://doi.org/10.3233/SW-222886)
- [Ontology Design Pattern considerations](https://doi.org/10.3233/SW-150202)
- [LLMs4OL 2026 challenge](https://sites.google.com/view/llms4ol2026/challenge-overview)
- [OAEI 2025 results](https://oaei.ontologymatching.org/2025/results/index.html)

### LLM-to-ontology and query grounding
- [TogoMCP (2026)](https://doi.org/10.1093/database/baag042)
- [FIRESPARQL (2025)](https://arxiv.org/abs/2508.10467)
- [CoA-Text2OWL (2025)](https://doi.org/10.1016/j.procs.2025.09.241)
- [LLMs4OL 2025 challenge](https://sites.google.com/view/llms4ol2025/challenge-overview)

### Retrieval and evaluation
- [RAG vs. GraphRAG: A Systematic Evaluation and Key Insights](https://arxiv.org/abs/2502.11371)
- [When to Use Graphs in RAG / GraphRAG-Bench](https://arxiv.org/abs/2506.05690)

### Standards and implementations
- [W3C OWL 2 Profiles](https://www.w3.org/TR/owl2-profiles/)
- [W3C SHACL](https://www.w3.org/TR/shacl/)
- [W3C PROV-O](https://www.w3.org/TR/prov-o/)
- [pySHACL](https://github.com/RDFLib/pySHACL)
- [Apache Jena SHACL](https://jena.apache.org/documentation/shacl/)
- [ROBOT: A Tool for Automating Ontology Workflows](https://pmc.ncbi.nlm.nih.gov/articles/PMC6664714/)
- [OBO Academy ontology release workflow](https://oboacademy.github.io/obook/lesson/developing-an-obo-ontology/)

### Competitive baseline
- [Semantica repository](https://github.com/semantica-agi/semantica)
- [Semantica ontology generator source](https://github.com/semantica-agi/semantica/blob/main/semantica/ontology/llm_generator.py)
- [Semantica competency-question source](https://github.com/semantica-agi/semantica/blob/main/semantica/ontology/competency_questions.py)
- [Semantica ontology quality gate source](https://github.com/semantica-agi/semantica/blob/main/semantica/ontology/quality_gate.py)

---

## 9. Immediate implementation order

Start with these issues, in order:

1. OW-001 — benchmark and competitive baseline.
2. OW-002 — requirements and project manifest.
3. OW-003 — semantic architecture decisions.
4. OW-005 — canonical ontology model.
5. OW-008 — executable competency questions.
6. OW-009 — ontology quality gate.
7. OW-014 — task-scoped semantic capsule.
8. OW-016 — typed semantic query IR.
9. OW-017 — SPARQL compiler and safe execution.
10. OW-023 — source artifact and evidence preservation.
11. OW-024 — typed assertions.
12. OW-025 — bitemporal lifecycle.
13. OW-028 — adaptive context compiler.
14. OW-031 — evaluation harness.
15. OW-032 — latency and cost benchmarks.

The first public milestone should demonstrate that OrgWeft can reliably answer a set of predefined enterprise questions from an evolving ontology and evidence-backed graph. Additional connectors and integrations should follow that proof, not precede it.
