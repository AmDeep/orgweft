# Ontology Capability Matrix

| Construct | Status | Notes |
|---|---|---|
| RDF graph and RDFLib serializations | supported | Basic RDF authoring and RDFLib serializers |
| OWL ontology/classes/properties | supported | Useful subset; not a complete OWL editor |
| Individuals/literals/relationships | supported | Basic authoring |
| Imports and SKOS concepts | partial | IRI declaration/basic concepts; no full repository/import manager |
| Property characteristics/restrictions | partial | Selected constructs; no reasoner conformance claim |
| SHACL Core | experimental | Optional pySHACL adapter |
| OWL EL/QL/RL/DL profiles | unsupported | No profile validator or full reasoner conformance |
| Entailment/classification/consistency | unsupported | Explicit unsupported reasoner adapter |
| Round-trip conformance | partial | Basic tests only |

The reasoner protocol declares profiles and capabilities separately. The in-package
`UnsupportedReasonerAdapter` fails explicitly; it must not be interpreted as a reasoner.
