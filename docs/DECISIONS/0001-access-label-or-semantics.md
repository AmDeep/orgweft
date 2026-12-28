# ADR 0001: Make Access-Label Matching Explicit

## Status

Accepted for the SQLite reference backend, 2026-12-27.

## Context

`AccessContext.can_access()` and `ScopePolicy.allows()` had inconsistent label semantics:
intersection versus subset. A plain set cannot establish whether labels mean required
classifications or alternative audience tags. Treating a mixed set such as `{"public", "secret"}`
as alternatives could disclose restricted content.

## Decision

Expose two named modes through `AccessLabelMatchMode` and use `ALL_OF` by default:

- tenant identity must match;
- records with no labels are denied in either mode;
- `ALL_OF` requires every record label to be granted by the caller;
- `ANY_OF` allows a record when any record label is granted.

`ANY_OF` must be selected explicitly by a trusted application boundary when labels are
alternative audiences. Do not use it for cumulative classifications or compartments.

## Consequences

`ScopePolicy` and the SQLite store use the same mode. Under `ALL_OF`, derived records inherit the
union of input restrictions; under `ANY_OF`, they inherit only labels shared by every input. These
rules prevent a derived record from broadening access under the selected mode.

The mode does not authenticate callers, prove that the application selected the right policy, or
provide a complete policy language. The FastAPI tenant and label headers remain development-only.
