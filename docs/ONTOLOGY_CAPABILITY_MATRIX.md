# Ontology Capability Matrix

This matrix describes the current `OntologyManager` implementation. "Experimental" means an
implementation exists but has limited conformance or validation; "unsupported" means no claim is made.

| Construct | Status | Notes |
|---|---|---|
| RDF graph and standard RDFLib serializations | supported | Turtle/RDF/XML/JSON-LD/NT compatibility depends on RDFLib |
| OWL ontology and version annotations | supported | Basic ontology metadata |
| OWL classes and subclass hierarchy | supported | Authoring and RDF output |
| Object/datatype properties | supported | Domain/range authoring |
| Individuals and assertions | supported | Basic RDF individuals/literals/relationships |
| Labels/comments/annotations | supported | RDF/RDFS/SKOS annotations |
| Property inverse/equivalence | supported | Basic RDF axioms |
| Property characteristics | partial | Selected characteristics; no reasoner conformance claim |
| Class equivalence/disjointness | supported | Basic RDF axioms |
| Cardinality restrictions | partial | Construct authoring; profile/reasoner semantics not conformance-tested |
| Imports | supported | IRI declaration; resolution/caching is not a general import manager |
| SKOS concepts | partial | Concept/label/definition/scheme authoring |
| SHACL Core | experimental | Optional pySHACL adapter; no claim beyond adapter/dependency behavior |
| OWL 2 EL/QL/RL profile detection | unsupported | No implemented profile validator |
| OWL 2 DL reasoning | unsupported | No complete reasoning adapter or conformance claim |
| Entailment, classification, consistency | unsupported | No reasoner-backed implementation |
| Round-trip conformance | partial | Basic tests only; not every construct has a round-trip gold suite |

Unsupported constructs must remain unsupported or be reported explicitly. RDF axioms are not inferred
facts or validated logical entailments.
