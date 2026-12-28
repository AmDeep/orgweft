# OrgWeft Roadmap Issue Map

Point-in-time mapping of OW-001–OW-044 to the audited repository. Status means repository evidence,
not issue acceptance unless tests and issue criteria are both satisfied.

| Issue | Milestone | Relevant code/docs | State | Evidence/notes |
|---|---|---|---|---|
| OW-001 | M0 | README, ORGWEFT_GITHUB_ROADMAP.md | partial | Competitive claims require pinned reproducible benchmarks; not present |
| OW-002 | M0 | README, ROADMAP.md | partial | Project requirements exist; formal scope manifest still needed |
| OW-003 | M0 | docs/DECISIONS | partial | One ADR added; broader foundation ADR set remains |
| OW-004 | M0 | SECURITY.md, docs/GOVERNANCE_SECURITY.md, docs/DECISIONS/0001-access-label-or-semantics.md, tests/test_security_policy.py | partial | Integration candidate adds explicit all-of/any-of modes and fail-closed tests; production authentication, deletion, and retention remain open |
| OW-005 | M1 | ontology.py, models.py | partial | Canonical subset exists; versioned ontology object model incomplete |
| OW-006 | M1 | models.py, ontology.py | not started | No governed glossary service |
| OW-007 | M1 | ontology.py | not started | No curated pattern library/composer |
| OW-008 | M1 | competency.py, cli.py, examples/competency, tests/test_competency.py | partial | Candidate branch adds versioned suites and thresholds, typed schema/data fixtures, structure/query checks, traces, and a CI-friendly report; no benchmark dataset or concrete reasoner is included |
| OW-009 | M1 | competency.py, tests/test_competency.py, docs/COMPETENCY_QUESTIONS.md | partial | Candidate branch reports raw structural/query metrics and configurable thresholds; comprehensive import, restriction, logical, profile, and normalized-quality checks remain open |
| OW-010 | M1 | reasoning.py, competency.py, tests/test_competency.py | partial | Explicit unsupported-profile result is tested; no concrete reasoner adapter is included |
| OW-011 | M1 | ontology.py | not started | No alignment/mapping review workflow |
| OW-012 | M1 | — | not started | No ontology diff/migration/rollback |
| OW-013 | M1 | cli.py, ontology.py | partial | CLI validation exists; authoring proposals/diff incomplete |
| OW-014 | M2 | ontology.py | partial | Semantic capsule exists; task-scoped relevance planner incomplete |
| OW-015 | M2 | — | not started | No ontology-aware intent/entity linking |
| OW-016 | M2 | models.py, query.py, tests/test_query_insights.py | partial | Draft PR #52 adds RDF-term-safe joins and regression tests; not on main |
| OW-017 | M2 | models.py, query.py, tests/test_query_insights.py | partial | Draft PR #52 adds typed literal selectors/results; projection, dry-run, and correction remain open |
| OW-018 | M2 | — | not started | No governed metric model or SQL compiler |
| OW-019 | M2 | — | not started | No policy-aware semantic planning/execution |
| OW-020 | M2 | — | not started | No prompt-injection/hallucination control subsystem |
| OW-021 | M2 | — | not started | No CQ-first copilot |
| OW-022 | M2 | — | not started | No multi-role review workflow |
| OW-023 | M3 | ingest.py, storage.py | partial | Source records and checksums exist; revision registry and deletion lifecycle incomplete |
| OW-024 | M3 | models.py | partial | Assertion and epistemic status exist; richer claim/relation model incomplete |
| OW-025 | M3 | models.py, storage.py | partial | Valid/recorded time exist; point-in-time and lifecycle needs audit |
| OW-026 | M3 | models.py | not started | No explainable entity-resolution implementation |
| OW-027 | M3 | insights.py | partial | Simple repetition/conflict signals exist; truth-maintenance incomplete |
| OW-028 | M3 | context.py, storage.py | partial | Main uses bounded lexical retrieval; FTS5 full-corpus search remains in independent draft PR #51 and is not merged |
| OW-029 | M3 | — | not started | No decision/outcome memory |
| OW-030 | M3 | insights.py | partial | Simple insight signals exist; feedback/evidence workflow incomplete |
| OW-031 | M4 | tests | not started | No unified ontology/query/retrieval/answer harness |
| OW-032 | M4 | — | not started | No reproducible latency/cost benchmarks |
| OW-033 | M4 | storage.py | partial | Persistence exists; outbox/replay/recovery incomplete |
| OW-034 | M4 | models.py, storage.py, governance.py, tests/test_security_policy.py | partial | Draft PR #49 tests current source-policy revocation through events/evidence/assertions/context/insights; caches, vector/graph projections, deletion, and retention remain incomplete |
| OW-035 | M5 | protocols.py | partial | Protocol contracts exist; concrete connector adapters incomplete |
| OW-036 | M5 | api.py, cli.py | partial | Python API/CLI/FastAPI exist; MCP and unified contracts incomplete |
| OW-037 | M5 | README.md, docs | partial | Docs/examples exist; reference corpus needs scope/licensing |
| OW-038 | M5 | pyproject.toml, CITATION.cff, CHANGELOG.md, workflows | partial | Source and TestPyPI are 0.1.0a3; production PyPI and the latest GitHub release are 0.1.0a2; this branch corrects citation/changelog metadata without publishing |
| OW-039 | M5 | models.py, governance.py, storage.py, tests/test_governance_retrieve.py | not started on main | Integration candidate adds source-bound proposals and a single, audited review transition; no release to main yet |
| OW-040 | M5 | reasoning.py, tests/test_reasoning_semantic_ir.py | not started on main | Integration candidate adds a capability contract and explicit unsupported adapter; no concrete reasoner |
| OW-041 | M5 | tests | not started | No benchmark/retrieval quality harness |
| OW-042 | M5 | api.py, SECURITY.md | partial | API accepts development headers; no trusted authentication; documentation does not add an authentication boundary |
| OW-043 | M5 | workflows, docs/RELEASING.md | partial | OIDC publishing workflows exist; no post-upload index install/verification gate |
| OW-044 | unassigned | .github/workflows/ci.yml, storage.py, query.py, ontology.py | not started on main | Integration candidate makes mypy blocking; the issue remains open until the branch is merged and acceptance is verified |

## Test coverage and known gaps

| Test suite | Issues primarily covered | Current coverage gap
|---|---|---|
| tests/test_ontology.py | OW-005, OW-009, OW-013 | Small smoke-level suite; no broad RDF/OWL profile, round-trip, or ontology migration tests |
| tests/test_competency.py | OW-008, OW-009, OW-010 | Candidate branch tests structural failures, query validation, answerability separation, unsupported reasoning, and report output; no benchmark evaluation |
| tests/test_query_insights.py | OW-016, OW-017, OW-027, OW-030 | Draft PR #52 adds RDF-term identity, datatype/language, and invalid-plan tests; projection, cost limits, and semantic abstention remain untested |
| tests/test_ingest_context.py | OW-023, OW-024, OW-025, OW-033 | Basic persistence/idempotency only; no immutable source revisions, deletion lifecycle, outbox/replay, or point-in-time reconstruction |
| tests/test_governance_retrieve.py | OW-004, OW-034, OW-039 | Integration candidate tests both label modes, source-bound proposal review, principal attribution, and concurrent single-transition behavior |
| tests/test_security_policy.py | OW-004, OW-034 | Integration candidate tests tenant isolation, source-policy revocation, derived-data visibility, and both label modes; not merged |
| tests/test_protocols.py | OW-035, OW-036 | Protocol contracts only; no concrete connector/MCP end-to-end tests |
| tests/test_api.py | OW-036, OW-042 | Health smoke coverage only; PR #52 adds httpx2 to the dev extra so the test runs in CI; trusted-auth and tenant-boundary tests remain absent |
| tests/test_storage_search.py | OW-028, OW-041 | Added in draft PR #51; tests FTS5 search correctness but no measured retrieval-quality or latency benchmark |
| tests/test_reasoning_semantic_ir.py | OW-017, OW-040 | Present in draft PR #50; does not provide a concrete OWL reasoner |

## Dependencies and issue metadata

All 44 issues (#5–#48) are open and currently have no labels. Issues #5–#47 are assigned across the six M0–M5 milestones; #48 is unassigned. Milestones imply ordering but do not define blocked-by relationships. Issues #43–#47 have generic follow-on text rather than issue-specific acceptance criteria. Most earlier acceptance details live in ORGWEFT_GITHUB_ROADMAP.md; ROADMAP.md uses a different numbering scheme and should not be treated as a second issue source.
