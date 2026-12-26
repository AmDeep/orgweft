# Governance and Security

## Access-label model

OrgWeft currently uses alternative-tag (OR) semantics for access labels. A caller granted one of a
record's labels may access the record. A tenant mismatch or record with no labels fails closed.
Classification rules that require all labels (AND), compartments, inheritance, and exceptions are
not yet implemented and must not be represented as if they are.

`AccessContext` and `ScopePolicy` intentionally share this semantics. Applications may compose
additional policy rules, but must do so in a trusted policy boundary.

## API boundary

The FastAPI headers used for tenant and labels are development conveniences. They are not authentication
and must not be exposed as production authorization. Production deployments need a trusted identity
provider, policy service, and server-side tenant derivation.

## Storage boundaries

The SQLite reference backend applies tenant and label checks for supported reads, including source
policy tightening for events/evidence. This is not a complete authorization model and does not yet
cover every derived cache, vector index, graph projection, insight, audit, or deletion path.

## Threat model work

Security implementation should prioritize tenant isolation, fail-closed policy errors, prompt/source
injection, cross-tenant caches, derived-information disclosure, deletion propagation, audit integrity,
and retention/legal-hold behavior.
