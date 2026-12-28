# Continuation Audit

_Audited 2026-12-27 23:33 America/Toronto. Main baseline:_
`4c9f885e5aa63ad231962cf0dc044a93b5ef2380`. No PR was merged and no release was published.

## Repository state

| Work | Base | Head | State and evidence |
|---|---|---|---|
| PR #49 — access-label/security audit | `main` | `audit/security-labels` at `386df104` | Draft; checks passed; no reviews or comments |
| PR #50 — quality gate/proposal lifecycle | `main` | `m0/mypy-quality-gate` at `6da1693` | Draft; checks passed; no reviews or comments |
| PR #51 — SQLite FTS5 search | `main` | `feature/sqlite-full-text-retrieval` at `cb58c254` | Draft; checks passed; no reviews or comments |
| PR #52 — RDF-term query semantics | `m0/mypy-quality-gate` | `feature/query-rdf-term-semantics` at `c1bd6341` | Draft; checks passed; no reviews or comments; correctly stacked on #50 |
| PR #53 — reconciled foundation | `main` | `integration/foundation-reconciled` at `69352b1` | Draft; mergeable; build and Python 3.10–3.13 checks passed |

The four product PRs #49–#52 had zero submitted reviews, issue comments, or inline review
comments when checked. PR #49 and #50 contain duplicated access-label and proposal-lifecycle
changes. The continuation branch integrates their non-duplicated work and resolves the label
meaning explicitly rather than silently selecting OR semantics.

`retrieval/fts-full-corpus` still points to the same commit as `main` and has no associated PR.
Dependabot PRs #1–#4 remain open with successful CI runs. No branch was deleted or force-pushed.

## Integrated foundation decisions

- Access-label matching is explicit: `all_of` is the conservative default; `any_of` is opt-in.
  SQLite persists the selected mode and rejects reopening a database with a different mode.
- Empty record labels fail closed. Derived events, evidence, assertions, and proposals cannot
  broaden the restrictions of their parent records under the selected mode.
- Reads recheck current source access. Extraction proposal creation and review require a
  principal, source visibility, the current source checksum, and a transactionally guarded
  one-time review transition.
- The threat model and API notes do not claim that development headers provide trusted
  authentication. Production authentication, deletion, retention, and independent security
  review remain open.
- Mypy is a blocking CI check on the integration branch. Reasoner capability contracts remain
  explicit; no concrete reasoner is claimed.

## Separate implementation slices

- PR #51's FTS5 change remains independent of the foundation. It fixes a correctness gap where
  recent-row limits could hide older matches; the no-FTS5 path scans the tenant corpus. No
  performance claim has been measured.
- PR #52 remains a separate query-semantics change after the foundation. It preserves RDF-term
  identity across joins and exposes typed literal results while retaining legacy string fields.
- At this snapshot, `integration/fts-on-foundation` and `integration/query-on-foundation` are
  replacement branches prepared locally. Their draft PRs remain to be opened; #51 and #52 remain
  open until the owner decides how to supersede them.
- The next quality slice is deterministic competency-question evaluation, separate from storage
  retrieval and query-engine changes.

## Issues and milestones

- The repository has 44 open roadmap issues, #5–#48. All are unlabeled and have no comments.
  Twelve labels exist in the repository catalog, but none is applied to these issues.
- Milestones M0–M5 contain 4, 9, 9, 8, 4, and 9 open issues respectively. Issue #48 is the only
  open issue without a milestone.
- Issue bodies and comments contain no explicit blocked-by links. Issues #43–#47 have generic
  follow-on acceptance text; the canonical issue map now records the specific implementation
  status and remaining gaps. No issue is closed by this work.
- OW-039 proposal review and OW-044 blocking type checks are implemented on PR #53's branch but
  are not on `main`; OW-040 has an explicit unsupported-reasoner contract, not a concrete engine.
- OW-042 still lacks trusted authentication. OW-043 still needs post-upload TestPyPI installation
  verification. OW-028 and OW-016/OW-017 remain represented by their separate draft branches.

## Version and release state

- Source metadata and TestPyPI identify version `0.1.0a3`; production PyPI and the latest GitHub
  release/tag remain `0.1.0a2`.
- The integration branch updates citation metadata to `0.1.0a3` and keeps new work under
  `Unreleased`; it does not retroactively describe unreleased changes as part of an alpha release.
- The TestPyPI workflow still lacks an install-from-index verification step after upload. No
  release or package publication was attempted.

## Verification

For PR #53's foundation branch, local verification on Python 3.12 completed with:

- 37 tests passed.
- Ruff passed.
- Mypy passed for all package modules.
- Wheel and source archive built; Twine checks passed.
- A clean target install passed package import and CLI-help checks.

The repository CI separately passed its Python 3.10–3.13 matrix and build checks for PR #53.
The API smoke test passed locally; the environment without the optional `httpx2` test dependency
emitted a Starlette deprecation warning. PR #52 adds that development dependency.

No benchmark result is claimed. The full local matrix was not reproduced; use the passing CI
matrix as the cross-version evidence.

## Next steps

1. Review the integrated foundation PR #53; do not merge it without owner approval.
2. Open the FTS5 and typed-query replacement branches as separate drafts based on the foundation.
3. Run their combined tests, mypy, package build, and clean-wheel checks; keep their scopes separate.
4. Add post-upload TestPyPI install verification as an independent release-workflow PR.
5. Begin the deterministic competency-question and ontology-quality slice as a separate PR only
   after the foundation checks remain green.
6. Update existing roadmap issues with exact PR evidence and acceptance status; do not create
   duplicates or close issues before their criteria are met.

## Follow-up snapshot — 2026-12-27 23:50 America/Toronto

No PR has been merged, no issue has been closed, and no release has been published.

| PR | Base | Head | Latest observed state |
|---|---|---|---|
| #53 — reconciled foundation | `main` | `integration/foundation-reconciled` at `17a5f8d` | Draft, clean; build and Python 3.10–3.13 checks passed |
| #54 — FTS5 search | `integration/foundation-reconciled` | `integration/fts-on-foundation` at `5c35a01` | Draft, clean; build and Python 3.10–3.13 checks passed |
| #55 — typed query semantics | `integration/foundation-reconciled` | `integration/query-on-foundation` at `5d1aac2` | Draft, clean; no check-runs were returned for the inspected head |
| #56 — TestPyPI verification | `main` | `release/testpypi-index-verification` at `2bdcac4` | Draft, clean; build and Python 3.10–3.13 checks passed |
| #57 — executable competency checks | `integration/query-on-foundation` | `feature/executable-competency-questions` at `e771e6d` | Draft; Python 3.10, 3.12, and 3.13 checks in progress; Python 3.11 queued |

PR #57 implements the first scoped portion of existing issues #12 (OW-008) and #13 (OW-009).
It adds versioned suite models and quality-gate thresholds; typed per-question RDF fixtures;
explicit class, property, hierarchy, characteristic, direction, query-shape, and answer-count
checks; and a JSON CLI report that separates ontology structure from instance answerability.
No new issue was opened because the roadmap already has matching issues. The issue map records
the candidate implementation and remaining work. No benchmark dataset or external reasoner was
used; reasoning and full OWL profile checks remain explicitly unsupported.

Local Python 3.12 verification for the PR #57 head passed: 59 tests, Ruff, mypy, source/wheel
build, Twine, clean wheel import, and CLI-help smoke. The example suite also passes through the
CLI. The candidate does not claim comprehensive ontology quality, OWL profile conformance, or
benchmark results.

## Next targets

1. Review PR #57's Python 3.10–3.13 checks and keep the draft stacked on the typed-query branch.
2. Complete the remaining acceptance criteria for #12 and #13, including broader ontology
   representation, imports, restrictions, and quality findings.
3. Continue OW-005 (#9) canonical RDF/OWL modeling and round-trip coverage before expanding
   structural quality checks.
4. Evaluate a real optional reasoner and its profile support for OW-010 (#14); keep unsupported
   profiles blocked until a tested adapter exists.
