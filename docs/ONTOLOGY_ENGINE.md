# Ontology Engine

OrgWeft's ontology layer uses RDFLib to create and serialize RDF/RDFS/OWL vocabularies. It supports
classes, object and datatype properties, individuals, relationships, restrictions, and standard RDF
serializations. Optional SHACL validation is available through the `shacl` extra.

RDF represents resources and triples; OWL adds richer vocabulary for describing classes and properties;
SKOS is useful for controlled concept schemes and preferred/alternate labels. OrgWeft does not claim
full OWL 2 DL reasoning. Perform reasoning and equivalence-sensitive validation with a dedicated
reasoner or the appropriate optional integration.
