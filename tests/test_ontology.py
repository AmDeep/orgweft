from rdflib.namespace import OWL, RDF, RDFS

from orgweft import OntologyManager


def test_authoring_and_serialization_round_trip():
    ontology = OntologyManager("https://example.org/test/", "Test Ontology")
    person = ontology.add_class("Person", label="Person")
    project = ontology.add_class("Project", label="Project")
    owns = ontology.add_object_property("owns", domain=person, range=project)
    ontology.add_datatype_property("name", domain=person)
    ontology.add_individual("alice", person, label="Alice")
    ontology.add_individual("project-1", project, label="Project 1")
    ontology.add_relationship("alice", "owns", "project-1")

    assert (person, RDF.type, OWL.Class) in ontology.graph
    assert (owns, RDFS.domain, person) in ontology.graph
    assert len(ontology.graph) >= 10
    turtle = ontology.serialize(format="turtle")
    assert "Person" in turtle


def test_basic_validation_detects_missing_domain_range():
    ontology = OntologyManager("https://example.org/test/", "Test")
    prop = ontology.uri("broken")
    ontology.graph.add((prop, RDF.type, OWL.ObjectProperty))
    issues = ontology.validate_basic()
    assert any("no declared domain" in item for item in issues)
    assert any("no declared range" in item for item in issues)


def test_semantic_capsule_only_returns_relevant_terms():
    ontology = OntologyManager("https://example.org/test/", "Test")
    ontology.add_class("Customer", label="Customer")
    ontology.add_class("Invoice", label="Invoice")
    ontology.add_object_property("hasInvoice", domain="Customer", range="Invoice")
    capsule = ontology.build_semantic_capsule("customer invoice", max_terms=2)
    assert len(capsule.terms) == 2
    assert capsule.omitted_term_count >= 1
