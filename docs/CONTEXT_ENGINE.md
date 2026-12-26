# Context Engine

The context engine compiles source-linked evidence and assertions under tenant and access-label scope.
Records distinguish valid time from recorded time and preserve source evidence spans. SQLite uses
FTS5 indexes to find matching event and assertion candidates across the tenant's full corpus, then
applies current record/source access checks and deterministic lexical ranking before the context
compiler applies its item and token budgets. Older relevant records are not dropped merely because
they fall outside a recent-row window.

FTS5 uses SQLite's `unicode61` tokenizer and OR matching across multi-character query terms. The
SQLite store backfills the indexes once for existing databases and updates each index in the same
transaction as its corresponding event or assertion insert. If the SQLite build omits FTS5, OrgWeft
falls back to scanning all records for the requested tenant; this preserves search correctness but
is slower for large corpora. Ranking remains lexical and is not embedding-based.

Applications must apply policy decisions for sensitive evidence. OrgWeft's access-label filtering is
not a substitute for a complete authorization system.
