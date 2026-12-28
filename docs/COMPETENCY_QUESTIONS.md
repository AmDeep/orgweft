# Executable competency questions

OrgWeft can validate a versioned JSON suite of competency questions against an RDF ontology and
an optional instance graph. A suite stores stable question IDs, wording, intent, domain, priority,
status, source references, structural requirements, and optional constrained query plans.

Queries use the typed triple-pattern contract. Suites cannot contain raw SPARQL strings. A CQ
query may declare required binding names and expected RDF term types; the query engine validates
the plan against the ontology graph and evaluates it only against the supplied instance graph.
Each question may also carry a typed `CQFixture` with separate schema and instance triples. Fixture
terms distinguish IRIs, blank nodes, and literals, including literal datatype or language tags.
Queries can optionally set minimum and maximum binding counts. The evaluator applies those bounds
when data exists; missing instance data remains a warning rather than a structural ontology
failure.

## Run the example

```bash
orgweft competency validate \
  examples/competency/ontology.ttl \
  --suite examples/competency/suite.json \
  --instances examples/competency/instances.ttl \
  --report build/competency-quality.json
```

The command prints the JSON quality report and optionally writes the same report to `--report`.
It exits with code `0` when every question passes, and `1` when a question fails or is blocked.
Invalid RDF or malformed suite JSON is reported as an error rather than converted into a pass.
Each suite versions its `quality_gate` thresholds with its suite version. Failed and blocked
questions are disallowed by default; warnings remain visible but do not fail the gate unless
`max_warning_findings` is set. The report includes `quality_gate_passed` and preserves every
per-question failure even when a suite threshold allows the gate to pass.

## What the first evaluator checks

- Declared OWL/RDFS classes and object/datatype property kinds.
- Explicit property domain and range declarations requested by a question.
- Requested functional, inverse-functional, transitive, symmetric, asymmetric, reflexive, and
  irreflexive property characteristics.
- Required subclass paths using declared `rdfs:subClassOf` edges.
- Reversed explicit domain/range declarations reported as a relation-direction finding.
- Typed query-plan validity and query execution against the instance graph.
- Required binding names and expected IRI, blank-node, or literal result types.
- Optional minimum and maximum result-binding counts when answer data is present.

Each result separates structural adequacy, logical adequacy, query adequacy, and data
answerability. A structurally adequate ontology with no matching instance data reports
`CQ_NO_INSTANCE_DATA` as a warning; it does not fail the ontology. A requested reasoning profile
is `blocked` because this slice does not include a concrete reasoner. It never records an
unsupported reasoning check as passed.

The suite's `draft`, `active`, and `retired` status is preserved in each trace. The current
evaluator runs every question explicitly included in the suite, regardless of lifecycle status.

The quality report contains raw counts for class/property/hierarchy checks, query-plan validity,
answerability, and fixture triples, along with per-question findings, traces, runtime, tool
versions, and unsupported-check notes. `normalized_metrics` stays empty: the package does not
reduce ontology quality to an unvalidated aggregate score. Graph-level ontology totals count the
shared ontology input; per-question fixture triple counts are reported separately.

## Current limits

This evaluator does not resolve imports, infer domain/range axioms, test OWL consistency, assess
class satisfiability, evaluate restrictions/cardinality, or claim full OWL profile conformance.
Domain/range, property-characteristic, and hierarchy checks use explicit graph declarations only.
The binding-count constraint is not OWL cardinality reasoning. A report therefore describes these
implemented checks, not comprehensive ontology quality.

CQ4OE and OQuaRE are listed as research references. This slice does not download or redistribute
their datasets and does not claim CQ4OE benchmark results or OQuaRE conformance.
