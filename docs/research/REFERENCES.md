# Research and implementation references

This list is a starting bibliography, not an endorsement of every implementation claim. Pin paper versions and benchmark commits before publishing comparative results.

## Ontology engineering and lifecycle

- CQ4OE (2026), competency-question-driven ontology engineering benchmark. https://arxiv.org/abs/2609.26029
- CQ4OE project and benchmark: https://oeg-upm.github.io/cq4oe-benchmark/
- OQuaRE ontology quality model and metrics: https://github.com/tecnomod-um/oquare
- Li, Garijo and Poveda-Villalón (2026), *Large Language Models for Ontology Engineering: A Systematic Literature Review*. https://arxiv.org/abs/2607.11157
- Shimizu, Hammar and Hitzler, *Modular Ontology Modeling*. https://arxiv.org/abs/2202.10119
- NeOn methodology for ontology engineering. https://doi.org/10.1016/j.websem.2015.03.003
- ROBOT: an ontology workflow tool. https://robot.obolibrary.org/
- W3C OWL 2 Overview. https://www.w3.org/TR/owl2-overview/
- W3C SHACL. https://www.w3.org/TR/shacl/
- W3C PROV-O. https://www.w3.org/TR/prov-o/

## LLMs and ontology/query interfaces

- TogoMCP (2026), schema-guided natural-language querying of life-science knowledge graphs. https://doi.org/10.1093/database/baag064
- LLMs4OL 2026 challenge. https://llms4ol.inf.unibz.it/
- Ontology Alignment Evaluation Initiative (OAEI). https://oaei.ontologymatching.org/

## RDF query semantics

- W3C, RDF 1.1 Concepts and Abstract Syntax. https://www.w3.org/TR/rdf11-concepts/
- W3C, SPARQL 1.1 Query Language. https://www.w3.org/TR/sparql11-query/

## Graph retrieval and knowledge graphs

- Microsoft GraphRAG. https://github.com/microsoft/graphrag
- Graphiti. https://github.com/getzep/graphiti
- GraphRAG-Bench (2025). https://arxiv.org/abs/2506.08867

## Competitor study baseline

- Semantica repository: https://github.com/semantica-agi/semantica
- Semantica ontology LLM generator: https://github.com/semantica-agi/semantica/blob/main/semantica/ontology/llm_generator.py
- Semantica competency question manager: https://github.com/semantica-agi/semantica/blob/main/semantica/ontology/competency_questions.py

Competitive evaluations must run pinned versions with documented configuration, datasets, model names, prompts, compute resources and random seeds. Avoid comparing feature descriptions alone.
