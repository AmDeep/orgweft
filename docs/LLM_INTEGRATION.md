# LLM Integration

OrgWeft exposes ontology-aware semantic capsules and validated typed query plans. Semantic capsules
can provide relevant ontology terms and constraints to an application without serializing the entire
ontology. Query plans are constrained structures rather than arbitrary model-generated SPARQL.

LLM providers are not core runtime dependencies. Applications may generate candidate plans or text,
but should validate plans, evidence access, tenant scope, and output handling before execution.
