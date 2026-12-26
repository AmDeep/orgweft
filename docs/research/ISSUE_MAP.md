# OrgWeft Roadmap Issue Map

Point-in-time mapping of OW-001–OW-043 to the audited repository. Status means repository evidence,
not issue acceptance unless tests and issue criteria are both satisfied.

| Issue | Milestone | Relevant code/docs | State | Evidence/notes |
|---|---|---|---|---|
| OW-001 | M0 | README, ORGWEFT_GITHUB_ROADMAP.md | partial | Competitive claims require pinned reproducible benchmarks; not present |
| OW-002 | M0 | README, ROADMAP.md | partial | Project requirements exist; formal scope manifest still needed |
| OW-003 | M0 | docs/DECISIONS | partial | One ADR added; broader foundation ADR set remains |
| OW-004 | M0 | SECURITY.md, docs/GOVERNANCE_SECURITY.md | partial | Threat model and governance docs need expansion and adversarial tests |
| OW-005 | M1 | ontology.py, models.py | partial | Canonical subset exists; versioned ontology object model incomplete |
| OW-006 | M1 | models.py, ontology.py | not started | No governed glossary service |
| OW-007 | M1 | ontology.py | not started | No curated pattern library/composer |
| OW-008 | M1 | tests | not started | No executable competency-question suite |
| OW-009 | M1 | ontology.py | partial | Basic checks exist; no comprehensive quality gate |
| OW-010 | M1 | ontology.py | not started | No explicit profile/reasoner adapter matrix |
| OW-011 | M1 | ontology.py | not started | No alignment/mapping review workflow |
| OW-012 | M1 | — | not started | No ontology diff/migration/rollback |
| OW-013 | M1 | cli.py, ontology.py | partial | CLI validation exists; authoring proposals/diff incomplete |
| OW-014 | M2 | ontology.py | partial | Semantic capsule exists; task-scoped relevance planner incomplete |
| OW-015 | M2 | — | not started | No ontology-aware intent/entity linking |
| OW-016 | M2 | models.py, query.py | partial | Typed triple-pattern plan exists; broader semantic IR incomplete |
| OW-017 | M2 | query.py | partial | RDFLib execution exists; SPARQL compiler/dry-run/correction incomplete |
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
| OW-028 | M3 | context.py | partial | Lexical context compiler exists; adaptive routing incomplete |
| OW-029 | M3 | — | not started | No decision/outcome memory |
| OW-030 | M3 | insights.py | partial | Simple insight signals exist; feedback/evidence workflow incomplete |
| OW-031 | M4 | tests | not started | No unified ontology/query/retrieval/answer harness |
| OW-032 | M4 | — | not started | No reproducible latency/cost benchmarks |
| OW-033 | M4 | storage.py | partial | Persistence exists; outbox/replay/recovery incomplete |
| OW-034 | M4 | models.py, storage.py, governance.py | partial | Tenant/labels exist; complete propagation/deletion/retention incomplete |
| OW-035 | M5 | protocols.py | partial | Protocol contracts exist; concrete connector adapters incomplete |
| OW-036 | M5 | api.py, cli.py | partial | Python API/CLI/FastAPI exist; MCP and unified contracts incomplete |
| OW-037 | M5 | README.md, docs | partial | Docs/examples exist; reference corpus needs scope/licensing |
| OW-038 | M5 | pyproject.toml, workflows | partial | Packaging/publishing implemented; active 0.1.0a3 ahead of production |
| OW-039 | M5 | models.py | not started | No extraction proposal/review lifecycle |
| OW-040 | M5 | — | not started | No reasoner adapter/capability declarations |
| OW-041 | M5 | tests | not started | No benchmark/retrieval quality harness |
| OW-042 | M5 | api.py | partial | API boundary documented; authentication/authorization incomplete |
| OW-043 | M5 | workflows | partial | Publishing smoke-test workflow exists; release matrix/index verification incomplete |
