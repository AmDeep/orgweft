# Decision record: RDF term identity in typed queries

Status: Proposed for review

## Context

QueryCompiler previously converted bound RDF terms to strings and reconstructed every
bound term as a URIRef. That loses the distinction between an IRI and a literal with
the same lexical string, and it makes datatype- and language-specific query patterns
impossible. Value-equivalent literals can also have different RDF term identities.

RDF 1.1 defines literal term equality using the lexical form, datatype IRI, and
language tag. SPARQL graph-pattern matching joins on RDF terms, not on stringified
values. RDFLib's Python-level literal equality is not used as the query contract
here; OrgWeft compares explicit term keys. Language tags are normalized to lowercase,
which RDF 1.1 permits.

## Decision

- Keep RDFLib Node values in all intermediate bindings and compare typed RDF terms.
- Add datatype-IRI and language-tag selectors for literal objects.
- Reject ambiguous subject selectors and incompatible literal/object-property filters.
- Preserve the existing string triples and bindings for compatibility, and add
  typed_triples and typed_bindings with term type, lexical value, datatype, and language.
- Continue to accept only typed triple patterns; this change does not add raw SPARQL,
  projection, inference, domain/range reasoning, or query-cost estimation.

## Verification

Tests cover IRI-versus-literal join collisions, repeated-variable equality,
datatype-specific lexical matching, language-tag matching, invalid selector
combinations, and object/datatype-property mismatches.

## Sources

- W3C, RDF 1.1 Concepts and Abstract Syntax, literal term equality:
  https://www.w3.org/TR/rdf11-concepts/#literal-term-equality
- W3C, SPARQL 1.1 Query Language, RDF term matching:
  https://www.w3.org/TR/sparql11-query/#match
- Machine-readable source/claim mapping:
  research_registry.yaml
