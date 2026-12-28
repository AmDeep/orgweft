# Repository Audit

_Audit date: 2026-12-26. Point-in-time review of main, the full implementation brief, source/tests/docs/workflows, GitHub issues and open PRs, CI runs, release metadata, PyPI/TestPyPI records, and PyPI's Integrity API. This is not a security certification._

## Repository and release state

- Repository: [AmDeep/orgweft](https://github.com/AmDeep/orgweft), public; audited main commit: 4c9f885e5aa63ad231962cf0dc044a93b5ef2380.
- Source version in pyproject.toml and the runtime fallback is 0.1.0a3. Production PyPI and the latest GitHub release/tag are 0.1.0a2; TestPyPI has 0.1.0a3.
- The production publishing run [51920061479](https://github.com/AmDeep/orgweft/actions/runs/51920061479) and TestPyPI run [51920456251](https://github.com/AmDeep/orgweft/actions/runs/51920456251) completed successfully. Clean install/CLI smoke tests were recorded for the published alpha artifacts.
- Release metadata is inconsistent: CITATION.cff and a CHANGELOG.md section claim 0.1.0 dated 2026-12-26, while no 0.1.0 GitHub release or production PyPI artifact exists. The source and TestPyPI are at 0.1.0a3. Resolve this before the next public release; do not infer that 0.1.0 was published.
- Cryptographically verified all four published files with the official `pypi-attestations` 0.0.32 CLI against publisher repository `https://github.com/AmDeep/orgweft`: production PyPI 0.1.0a2 wheel and sdist, plus TestPyPI 0.1.0a3 wheel and sdist. TestPyPI artifacts were downloaded with their Integrity API provenance files and verified locally; the CLI's PyPI download mode rejects TestPyPI's separate file host, so `--staging` was not used (it targets the Sigstore staging trust root).
- The GitHub release workflow uses OIDC trusted publishing and a pypi environment. The TestPyPI workflow publishes successfully but does not install/verify the uploaded artifact from the index after upload.
- Do not publish or merge a release change while required quality gates and metadata are unresolved. PR #51 is still draft and its code is not on main.

## CI and open pull requests

- Main CI passed on commit 4c9f885e5aa63ad231962cf0dc044a93b5ef2380. The matrix tests Python 3.10–3.13; Ruff and mypy are configured on Python 3.12. Main still marks mypy continue-on-error, so typing is not a required gate.
- Draft PR #49 is clean; its latest audit-branch checks passed. Draft PR #50 is clean and all checks passed after removing mypy's continue-on-error setting. Draft PR #51 is a separate FTS5 storage slice; its Python test matrix and package build passed. Draft PR #52's query-semantics checks also passed. None has reviews or comments.
- PR #49 and #50 overlap in models.py, governance.py, storage.py, tests, and capability/security documentation. Reconcile them before treating either as ready to merge; do not duplicate their proposed changes.
- Dependabot PRs #1–#4 were refreshed against current main. Their Python 3.10–3.13 matrices and build checks all passed; all four are currently reported clean and remain open. This resolves the stale-base failures described in earlier runs without merging any PR.

## Issue and plan inventory

- There are 44 open roadmap issues (#5–#48). Issues #5–#47 are assigned to milestones M0–M5; #48/OW-044 has no milestone. All 44 currently have no labels or comments. Most issue bodies point to ORGWEFT_GITHUB_ROADMAP.md for acceptance details.
- No blocked-by relationships are documented in issue bodies/comments. Milestones imply ordering, not formal dependencies. ROADMAP.md and ORGWEFT_GITHUB_ROADMAP.md differ in issue count/numbering; keep one canonical mapping and avoid creating duplicates.
- Open implementation PRs are #49–#52. PR #49/#50 overlap; PR #51 is the FTS5 slice; PR #52 adds RDF-term-safe query joins and is stacked on #50. The latest checks for #49, #50, #51, and #52 passed. Dependabot PRs #1–#4 are clean after branch refresh and remain open.

## Source and test findings

- The implementation is a compact Python package with ontology, query, storage, context, ingestion, governance, insights, protocol, retrieval, API, and CLI modules. It is an alpha/reference implementation, not a complete production knowledge platform.
- Access semantics are inconsistent on main: AccessContext.can_access uses label intersection (OR), while ScopePolicy.allows uses subset semantics (AND). Draft PRs #49/#50 propose alternative-tag OR semantics and fail-closed empty labels. The security meaning of multiple labels is a product/threat-model decision; the proposal is not merged or accepted by this audit.
- The API accepts tenant/access values from development headers and has no trusted authentication boundary. Some errors expose exception text. Do not treat these headers as authorization.
- Main's QueryCompiler uses RDFLib but does not preserve RDF term identity through variable bindings: literals are converted to strings and later reconstructed as URIRefs. Draft PR #50's Node annotations improve typing, not runtime semantics. Draft PR #52 implements Node-preserving joins, datatype/language selectors, typed result fields, and plan validation; it is stacked on #50 and has not merged.
- SQLite stores source/event/evidence/assertion records and enforces tenant/access checks in application code. Source updates overwrite the source payload rather than retaining immutable revisions; ingestion writes source and event in separate transactions; no deletion/retention lifecycle or outbox/replay exists.
- Draft PR #51 adds FTS5 indexes with a full-tenant fallback scan when FTS5 is unavailable. It is not merged and has no retrieval-quality or latency benchmark.
- Ontology support is an RDFLib subset, not full OWL 2 DL. There is no configured reasoner, connector implementation, vector backend, or benchmark harness on main.
- Tests cover basic ontology, ingestion/context, query/insight, governance/retrieval, API, and protocols. Draft PR #52 adds query RDF-term/literal regression cases and enables the API health test in CI with httpx2. Query/ontology/API coverage remains small; there are no broad SHACL/reasoner, security-boundary, deletion, or benchmark suites.

## Research and documentation gaps

- No machine-readable research registry or benchmark harness is present in main. References are not consistently linked to verified versions, licenses, baselines, and measured results.
- The roadmap/reference material contains conflicting TogoMCP DOI suffixes (baag042 and baag064). Verify the primary publication before using either citation in an implementation decision.
- docs/RELEASING.md and docs/GITHUB_SETUP.md contain guidance that should be checked against the already-published alpha releases and current branch protections.

## Recommended sequence

1. Reconcile PR #49/#50 and obtain explicit product confirmation of label meaning before any access-policy semantic change is merged.
2. Align citation/changelog/version metadata and add post-upload index installation verification to the release workflow; do not publish until metadata and release gates agree.
3. Keep PR #51 independent; review PR #52 after its CI completes, with PR #50 as its prerequisite.
4. Map remaining issue acceptance criteria to concrete code/tests/dependencies and implement one dependency-coherent vertical slice per PR.

No PR has been merged and no release has been published as part of this audit.
