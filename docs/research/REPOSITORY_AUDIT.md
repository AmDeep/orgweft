# Repository Audit

_Audit date: 2026-12-26. Facts below were rechecked against the local checkout and GitHub/Python
package indexes. This is a point-in-time audit, not a security certification._

## Repository and release state

- Repository: [AmDeep/orgweft](https://github.com/AmDeep/orgweft), public, default branch `main`.
- Audit checkout commit: `4c9f885e5aa63ad231962cf0dc044a93b5ef2380`.
- The audit work is performed on a feature branch; implementation must not be pushed directly to
  `main` under the repository's coding brief.
- Local and repository `pyproject.toml` version: `0.1.0a3`.
- Production PyPI JSON lists `orgweft` `0.1.0a2`; the production release was
  [v0.1.0a2](https://github.com/AmDeep/orgweft/releases/tag/v0.1.0a2).
- TestPyPI JSON lists `0.1.0a1`, `0.1.0a2`, and `0.1.0a3`.
- The latest observed `main` CI and TestPyPI runs completed successfully; TestPyPI publication was
  workflow [51920456251](https://github.com/AmDeep/orgweft/actions/runs/51920456251).
- The production publishing run 51920061479 completed successfully after Trusted Publishing was
  corrected. The project is live at [PyPI](https://pypi.org/project/orgweft/) and install/CLI smoke
  tests for `0.1.0a2` were successful.

## Source and test baseline

The current implementation is mostly flat under `src/orgweft/`, including ontology, query, storage,
models, context, ingest, insights, governance, protocols, retrieval, API, and CLI modules. The
current suite has ontology, ingest/context, query/insights, governance/retrieval, API, and protocol
coverage.

The mypy CI step remains `continue-on-error: true`; it is not yet an enforced quality gate.

## Access-label audit

`AccessContext.can_access()` used tenant equality plus label intersection, while `ScopePolicy.allows()`
used subset semantics. This audit reconciles them to documented alternative-tag (OR) semantics:
a record is accessible if it has at least one label granted by the caller. Tenant must match and a
resource with no labels fails closed.

This is a useful local API rule, not a substitute for trusted authentication or policy evaluation.
The development API header boundary remains non-production.

Relevant code:

- [models.py](../../src/orgweft/models.py)
- [governance.py](../../src/orgweft/governance.py)
- [storage.py](../../src/orgweft/storage.py)
- [test_governance_retrieve.py](../../tests/test_governance_retrieve.py)

## Known limitations

- Ontology support is an RDFLib subset and not full OWL 2 DL.
- Query compilation needs deeper binding, join, datatype, scope, cost, and result-semantic validation.
- SQLite retrieval is a reference implementation and should not be assumed to provide full-corpus
  indexed retrieval under all workloads.
- Provider protocols exist, but concrete production extractors/vector/backends should not be inferred
  from protocol presence.
- The API accepts development headers and is not authentication or authorization.
- No benchmarks directory is present in the audited default branch.
- PyPI `0.1.0a2` is behind repository `0.1.0a3` and does not contain the later components.

## Open repository items

The roadmap issue set OW-001–OW-043 and follow-on OW-039–OW-043 should not be recreated. Open
Dependabot pull requests #1–#4 for checkout, setup-python, upload-artifact, and download-artifact
need individual compatibility review before merging.
