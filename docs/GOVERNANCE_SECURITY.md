# Governance and Security

## Threat model

### Assets

- Tenant-owned source content, events, evidence spans, assertions, and their identifiers.
- Context bundles and insight records derived from those objects.
- Access-label policies and the tenant identity selected by the application boundary.
- Local SQLite files and any future search indexes, graph projections, or caches.

### Trust boundaries and threats

The application that constructs `AccessContext` is trusted to authenticate the principal and derive
its tenant and allowed labels. OrgWeft's SQLite checks are a second enforcement boundary, not an
identity provider. Inputs from documents, connectors, and model-generated proposals are untrusted
data; their text must never be treated as policy or executable instructions.

The primary threats in the current reference backend are:

| Threat | Current control | Residual risk |
|---|---|---|
| Cross-tenant reads | Tenant equality is checked on record reads and tenant-scoped SQL queries | No production authentication or shared-database penetration certification |
| Empty or unmatched labels | Empty record labels and no matching label deny access | Labels are a simple tag set, not a complete policy language |
| Source policy tightened after ingestion | Current source policy is rechecked for events/evidence; assertions require their linked evidence to remain accessible | Old records may become unavailable after tightening; revisioned policy history is not implemented |
| Derived assertion leaks restricted evidence | Assertions are returned only when every linked evidence item and source is visible | General-purpose aggregate declassification rules are not implemented |
| Insight reveals hidden support | Insight detection reads only visible assertions and evidence | Persisted insights, caches, and future derived stores need their own policy propagation |
| Caller forges tenant or label headers | No server-side control in the development API | Anyone able to call that API can choose headers; it is unsafe to expose as production authorization |
| Prompt/source injection | Source text is stored as content, not policy | No general prompt-injection detection or isolation subsystem exists |
| Cross-tenant index/cache contamination | Current SQLite search queries include tenant scope and recheck record visibility | Vector, graph, shared cache, deletion, retention, audit, and legal-hold paths are not implemented |

The current code does not defend against a compromised host, a local database administrator, or an
application that intentionally constructs an over-permissive `AccessContext`. Deployments must protect
the database file and enforce identity and policy at a trusted server boundary.

## Access-label model

The reference backend exposes `AccessLabelMatchMode.ALL_OF` and `ANY_OF`, with `ALL_OF` as the
default. Both modes require a tenant match and deny records with no labels.

- `ALL_OF`: every label on the record must be present in the caller's allowed labels. This is the
  conservative default for cumulative restrictions.
- `ANY_OF`: at least one record label must be present in the caller's allowed labels. Use this only
  when labels are explicitly defined as alternative audiences.

`AccessContext`, `ScopePolicy`, and `SQLiteStore` share the selected mode. Applications must choose
`ANY_OF` at a trusted boundary only when the data model warrants it; the development API headers do
not provide such a trusted boundary.

Derived labels preserve the selected policy. Under `ALL_OF`, child records inherit the union of
input restrictions. Under `ANY_OF`, they inherit only labels shared by all inputs. Active assertions
require evidence, and reads recheck the assertion, every cited evidence record, and its current
source. Source revisions are also checked when a proposal is reviewed.

The modes do not implement compartment hierarchies, exceptions, declassification, policy history,
or production authentication. A set of labels still cannot express every enterprise policy.

## API boundary

The FastAPI headers used for tenant and labels are development conveniences. They are not authentication
and must not be exposed as production authorization. Production deployments need a trusted identity
provider, policy service, server-side tenant derivation, and authorization tests at every API boundary.

## Storage boundaries

The SQLite reference backend applies tenant and label checks for supported reads, including source
policy tightening for events, evidence, assertions, context, and current in-process insight generation.
This is not a complete authorization model and does not yet cover persisted insights, derived caches,
vector indexes, graph projections, audit, retention, or deletion paths.

## Security verification

`tests/test_security_policy.py` exercises the label truth table, tenant-isolated search/evidence/context,
read-time source-policy revocation, and prevention of insight aggregation from an inaccessible source.
Proposal tests also verify source authorization, restriction inheritance, principal attribution,
source-revision checks, and single-winner review transitions. These are regression checks for the
SQLite reference implementation; they are not a security certification or evidence that the
unimplemented production controls above exist.
