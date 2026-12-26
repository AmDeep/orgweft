# ADR 0002: Use SQLite FTS5 for local full-text candidate search

- Status: Accepted
- Date: 2026-12-26
- Related roadmap: OW-028 — Build context compiler and adaptive retrieval router

## Context

`SQLiteStore.search_events()` and `search_assertions()` previously selected only the newest
tenant-scoped rows before scoring them in Python. A relevant event could therefore disappear
from context simply because enough newer rows had been recorded. Raising the fixed candidate
limit would only postpone that correctness failure and would not provide indexed search.

The store already owns the SQLite write paths and `KnowledgeStore` already exposes search
operations, so this slice can improve the local backend without changing the public store protocol
or introducing a mandatory third-party dependency.

## Decision

Use SQLite FTS5 virtual tables as candidate indexes for event content and assertion subject,
predicate, and object values. Search with quoted OR terms generated from Unicode letter/digit
tokens, join candidates back to the base tables with a tenant predicate, apply existing record and
source access checks, then retain deterministic Python lexical ranking and the caller's result
limit. The result limit is applied after visibility checks and ranking.

Create a version marker and backfill existing rows once when an FTS5-capable store opens. Update
the FTS index in the same transaction as each event or assertion insert. If the SQLite runtime
does not provide FTS5, scan all records for the requested tenant and apply the same visibility and
ranking logic; this fallback is slower but does not silently drop older matching records.

## Alternatives considered

- Increase the fixed recent-row candidate limit: rejected because it still omits older matches.
- Scan the entire tenant corpus unconditionally: correct, but slower than indexed candidate lookup
  as local stores grow.
- Add an external search service: rejected for this reference backend because it would add
  operational complexity and a mandatory dependency without a measured need.

## Consequences and limitations

- The SQLite backend now uses an FTS5 virtual table when the runtime supports it.
- Existing databases incur a one-time index backfill; persisted event and assertion payloads are
  unchanged.
- Search remains lexical, uses SQLite's `unicode61` tokenizer, and does not provide vector ranking,
  phrase intent, learned relevance, or a general query-language interface.
- In runtimes without FTS5, search remains correct but uses a complete tenant scan.
- The indexes contain searchable content but not access labels; every candidate is still checked
  against tenant, record, evidence, and current source policy before it is returned.

## Research basis and implementation notes

- SQLite FTS5 documentation: https://www.sqlite.org/fts5.html
- FTS5 `MATCH` is used only for candidate selection. The query is parameterized and its terms are
  restricted to Unicode letters and digits before being quoted as a disjunction.
- Tests cover long-tail event/assertion matches, the no-FTS fallback, and backfilling existing rows.
