"""Standards-based RDF/OWL ontology authoring and semantic capsule generation."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import quote

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SKOS, XSD

from orgweft.models import SemanticCapsule, SemanticTerm


class OntologyError(ValueError):
    """Raised when an ontology operation is invalid or unsupported."""


class OntologyManager:
    """Create and inspect a useful subset of RDF/OWL constructs.

    This class is not a complete OWL 2 DL editor or reasoner. It authors common
    RDF/OWL axioms and delegates SHACL validation to the optional ``pyshacl`` extra.
    """

    def __init__(self, base_uri: str, name: str, version: str = "0.1.0") -> None:
        if not base_uri.startswith(("https://", "http://", "urn:")):
            raise OntologyError("base_uri must be an absolute http(s) or urn URI")
        self.base_uri = base_uri if base_uri.endswith(('/', '#')) else base_uri + "#"
        self.name = name
        self.version = version
        self.graph = Graph()
        self.ns = Namespace(self.base_uri)
        self.graph.bind("org", self.ns)
        self.graph.bind("owl", OWL)
        self.graph.bind("rdf", RDF)
        self.graph.bind("rdfs", RDFS)
        self.graph.bind("xsd", XSD)
        self.ontology_uri = URIRef(self.base_uri)
        self.graph.add((self.ontology_uri, RDF.type, OWL.Ontology))
        self.graph.add((self.ontology_uri, RDFS.label, Literal(name)))
        self.graph.add((self.ontology_uri, OWL.versionInfo, Literal(version)))

    @staticmethod
    def _slug(name: str) -> str:
        cleaned = re.sub(r"[^\w.-]+", "_", name.strip(), flags=re.UNICODE).strip("_.")
        if not cleaned:
            raise OntologyError("Term name must contain at least one alphanumeric character")
        return quote(cleaned, safe="_.-")

    def uri(self, name: str) -> URIRef:
        return URIRef(self.base_uri + self._slug(name))

    def _check_uri(self, value: str | URIRef) -> URIRef:
        uri = URIRef(str(value))
        if not str(uri).startswith(("https://", "http://", "urn:")):
            raise OntologyError(f"Expected an absolute URI, received {value!r}")
        return uri

    def add_class(
        self,
        name: str,
        *,
        label: str | None = None,
        definition: str | None = None,
        parent: str | URIRef | None = None,
        uri: str | URIRef | None = None,
    ) -> URIRef:
        term = self._check_uri(uri) if uri else self.uri(name)
        self.graph.add((term, RDF.type, OWL.Class))
        self.graph.add((term, RDFS.label, Literal(label or name)))
        if definition:
            self.graph.add((term, RDFS.comment, Literal(definition)))
        if parent:
            parent_uri = self._check_uri(parent) if str(parent).startswith(("http://", "https://", "urn:")) else self.uri(str(parent))
            self.graph.add((term, RDFS.subClassOf, parent_uri))
        return term

    def add_object_property(
        self,
        name: str,
        *,
        domain: str | URIRef | Iterable[str | URIRef],
        range: str | URIRef | Iterable[str | URIRef],
        label: str | None = None,
        definition: str | None = None,
        inverse_of: str | URIRef | None = None,
        characteristics: Iterable[str] = (),
        uri: str | URIRef | None = None,
    ) -> URIRef:
        prop = self._check_uri(uri) if uri else self.uri(name)
        self.graph.add((prop, RDF.type, OWL.ObjectProperty))
        self.graph.add((prop, RDFS.label, Literal(label or name)))
        self._add_domain_range(prop, RDFS.domain, domain)
        self._add_domain_range(prop, RDFS.range, range)
        if definition:
            self.graph.add((prop, RDFS.comment, Literal(definition)))
        if inverse_of:
            self.graph.add((prop, OWL.inverseOf, self._resolve_term(inverse_of)))
        characteristics_map = {
            "transitive": OWL.TransitiveProperty,
            "symmetric": OWL.SymmetricProperty,
            "asymmetric": OWL.AsymmetricProperty,
            "reflexive": OWL.ReflexiveProperty,
            "irreflexive": OWL.IrreflexiveProperty,
            "functional": OWL.FunctionalProperty,
            "inverse_functional": OWL.InverseFunctionalProperty,
        }
        for characteristic in characteristics:
            key = characteristic.strip().lower()
            if key not in characteristics_map:
                raise OntologyError(f"Unsupported property characteristic: {characteristic}")
            self.graph.add((prop, RDF.type, characteristics_map[key]))
        return prop

    def add_datatype_property(
        self,
        name: str,
        *,
        domain: str | URIRef | Iterable[str | URIRef],
        range: str | URIRef = XSD.string,
        label: str | None = None,
        definition: str | None = None,
        functional: bool = False,
        uri: str | URIRef | None = None,
    ) -> URIRef:
        prop = self._check_uri(uri) if uri else self.uri(name)
        self.graph.add((prop, RDF.type, OWL.DatatypeProperty))
        self.graph.add((prop, RDFS.label, Literal(label or name)))
        self._add_domain_range(prop, RDFS.domain, domain)
        self.graph.add((prop, RDFS.range, self._resolve_term(range)))
        if definition:
            self.graph.add((prop, RDFS.comment, Literal(definition)))
        if functional:
            self.graph.add((prop, RDF.type, OWL.FunctionalProperty))
        return prop

    def _resolve_term(self, term: str | URIRef) -> URIRef:
        value = str(term)
        if value.startswith(("http://", "https://", "urn:")):
            return self._check_uri(value)
        prefixes = {
            "rdf": str(RDF), "rdfs": str(RDFS), "owl": str(OWL),
            "xsd": str(XSD), "skos": str(SKOS),
        }
        if ":" in value:
            prefix, local = value.split(":", 1)
            if prefix in prefixes and local:
                return URIRef(prefixes[prefix] + local)
        return self.uri(value)

    def _add_domain_range(self, prop: URIRef, predicate: URIRef, values: Any) -> None:
        if isinstance(values, (str, URIRef)):
            values = [values]
        for value in values:
            self.graph.add((prop, predicate, self._resolve_term(value)))

    def add_individual(
        self,
        identifier: str | URIRef,
        class_uri: str | URIRef,
        *,
        label: str | None = None,
    ) -> URIRef:
        individual = self._resolve_term(identifier)
        cls = self._resolve_term(class_uri)
        self.graph.add((individual, RDF.type, cls))
        if label:
            self.graph.add((individual, RDFS.label, Literal(label)))
        return individual

    def add_relationship(
        self, subject: str | URIRef, predicate: str | URIRef, object_: str | URIRef
    ) -> None:
        self.graph.add((self._resolve_term(subject), self._resolve_term(predicate), self._resolve_term(object_)))

    def add_literal(
        self,
        subject: str | URIRef,
        predicate: str | URIRef,
        value: Any,
        *,
        datatype: URIRef | None = None,
        language: str | None = None,
    ) -> None:
        literal = Literal(value, datatype=datatype, lang=language)
        self.graph.add((self._resolve_term(subject), self._resolve_term(predicate), literal))

    def set_disjoint(self, class_a: str | URIRef, class_b: str | URIRef) -> None:
        self.graph.add((self._resolve_term(class_a), OWL.disjointWith, self._resolve_term(class_b)))

    def add_equivalent_class(self, class_a: str | URIRef, class_b: str | URIRef) -> None:
        self.graph.add((self._resolve_term(class_a), OWL.equivalentClass, self._resolve_term(class_b)))


    def add_annotation(self, term_uri: str | URIRef, property_uri: str | URIRef, value: str) -> None:
        """Attach a literal annotation (for example rdfs:comment or skos:definition)."""
        self.graph.add((self._resolve_term(term_uri), self._resolve_term(property_uri), Literal(value)))

    def add_equivalent_property(self, property_a: str | URIRef, property_b: str | URIRef) -> None:
        self.graph.add((self._resolve_term(property_a), OWL.equivalentProperty, self._resolve_term(property_b)))

    def add_import(self, ontology_uri: str | URIRef) -> None:
        self.graph.add((self.ontology_uri, OWL.imports, self._check_uri(ontology_uri)))

    def add_skos_concept(
        self, name: str, *, label: str, definition: str | None = None,
        scheme_uri: str | URIRef | None = None,
    ) -> URIRef:
        concept = self.uri(name)
        self.graph.add((concept, RDF.type, SKOS.Concept))
        self.graph.add((concept, SKOS.prefLabel, Literal(label)))
        if definition:
            self.graph.add((concept, SKOS.definition, Literal(definition)))
        if scheme_uri:
            self.graph.add((concept, SKOS.inScheme, self._resolve_term(scheme_uri)))
        return concept

    def add_cardinality_restriction(
        self,
        class_uri: str | URIRef,
        property_uri: str | URIRef,
        *,
        cardinality: int,
        kind: str = "exact",
        qualified_class: str | URIRef | None = None,
    ) -> BNode:
        if cardinality < 0:
            raise OntologyError("cardinality must be non-negative")
        predicate = {"min": OWL.minCardinality, "max": OWL.maxCardinality, "exact": OWL.cardinality}.get(kind)
        if predicate is None:
            raise OntologyError("kind must be one of: min, max, exact")
        restriction = BNode()
        self.graph.add((restriction, RDF.type, OWL.Restriction))
        self.graph.add((restriction, OWL.onProperty, self._resolve_term(property_uri)))
        self.graph.add((restriction, predicate, Literal(cardinality, datatype=XSD.nonNegativeInteger)))
        if qualified_class:
            # Qualified restrictions require qualifiedCardinality predicates; use OWL.onClass.
            qualified_predicate = {
                "min": OWL.minQualifiedCardinality,
                "max": OWL.maxQualifiedCardinality,
                "exact": OWL.qualifiedCardinality,
            }[kind]
            self.graph.remove((restriction, predicate, None))
            self.graph.add((restriction, qualified_predicate, Literal(cardinality, datatype=XSD.nonNegativeInteger)))
            self.graph.add((restriction, OWL.onClass, self._resolve_term(qualified_class)))
        self.graph.add((self._resolve_term(class_uri), RDFS.subClassOf, restriction))
        return restriction

    def parse(self, source: str | Path, *, format: str = "turtle") -> None:
        self.graph.parse(str(source), format=format)

    def serialize(self, destination: str | Path | None = None, *, format: str = "turtle") -> str:
        data = self.graph.serialize(destination=destination, format=format)
        return data.decode() if isinstance(data, bytes) else str(data)

    def validate_basic(self) -> list[str]:
        issues: list[str] = []
        for term in self.graph.subjects(RDF.type, OWL.ObjectProperty):
            if not list(self.graph.objects(term, RDFS.domain)):
                issues.append(f"Object property {term} has no declared domain")
            if not list(self.graph.objects(term, RDFS.range)):
                issues.append(f"Object property {term} has no declared range")
        for term in self.graph.subjects(RDF.type, OWL.DatatypeProperty):
            if not list(self.graph.objects(term, RDFS.domain)):
                issues.append(f"Datatype property {term} has no declared domain")
            if not list(self.graph.objects(term, RDFS.range)):
                issues.append(f"Datatype property {term} has no declared range")
        for subject, predicate, obj in self.graph:
            if not isinstance(subject, (URIRef, BNode)) or not isinstance(predicate, URIRef):
                issues.append(f"Invalid RDF triple: {(subject, predicate, obj)!r}")
        return issues

    def validate_shacl(self, shapes_graph: Graph | str | Path) -> dict[str, Any]:
        try:
            from pyshacl import validate  # type: ignore[import-not-found]
        except ImportError as exc:
            raise RuntimeError("SHACL support requires `pip install orgweft[shacl]`") from exc
        shapes = shapes_graph if isinstance(shapes_graph, Graph) else Graph().parse(str(shapes_graph), format="turtle")
        conforms, report_graph, report_text = validate(
            self.graph,
            shacl_graph=shapes,
            inference="none",
            abort_on_first=False,
            allow_infos=True,
            allow_warnings=True,
        )
        return {
            "conforms": bool(conforms),
            "report_text": str(report_text),
            "report_turtle": report_graph.serialize(format="turtle"),
        }

    def build_semantic_capsule(self, query: str, *, max_terms: int = 30) -> SemanticCapsule:
        if max_terms < 1:
            raise ValueError("max_terms must be positive")
        tokens = {t.lower() for t in re.findall(r"[A-Za-z0-9_]+", query) if len(t) > 2}
        candidates: list[tuple[int, SemanticTerm]] = []
        all_terms = set(self.graph.subjects(RDF.type, OWL.Class))
        all_terms.update(self.graph.subjects(RDF.type, OWL.ObjectProperty))
        all_terms.update(self.graph.subjects(RDF.type, OWL.DatatypeProperty))
        for uri in all_terms:
            term_types = list(self.graph.objects(uri, RDF.type))
            if OWL.Class in term_types:
                kind = "class"
            elif OWL.ObjectProperty in term_types:
                kind = "object_property"
            else:
                kind = "datatype_property"
            label = next((str(v) for v in self.graph.objects(uri, RDFS.label)), None)
            definition = next((str(v) for v in self.graph.objects(uri, RDFS.comment)), None)
            local = str(uri).rsplit("#", 1)[-1].rsplit("/", 1)[-1]
            searchable = " ".join([local, label or "", definition or ""]).lower()
            matches = sorted(token for token in tokens if token in searchable)
            score = len(matches)
            if score:
                domains = [str(v) for v in self.graph.objects(uri, RDFS.domain)]
                ranges = [str(v) for v in self.graph.objects(uri, RDFS.range)]
                parents = [str(v) for v in self.graph.objects(uri, RDFS.subClassOf) if isinstance(v, URIRef)]
                characteristics_map = {
                    "transitive": OWL.TransitiveProperty,
                    "symmetric": OWL.SymmetricProperty,
                    "asymmetric": OWL.AsymmetricProperty,
                    "reflexive": OWL.ReflexiveProperty,
                    "irreflexive": OWL.IrreflexiveProperty,
                    "functional": OWL.FunctionalProperty,
                    "inverse_functional": OWL.InverseFunctionalProperty,
                }
                characteristics = [name for name, rdf_type in characteristics_map.items()
                                   if (uri, RDF.type, rdf_type) in self.graph]
                constraints: list[str] = []
                if kind == "class":
                    for restriction in self.graph.objects(uri, RDFS.subClassOf):
                        if isinstance(restriction, BNode) and (restriction, RDF.type, OWL.Restriction) in self.graph:
                            on_property = next(self.graph.objects(restriction, OWL.onProperty), None)
                            for label_name, predicate in (("min", OWL.minCardinality),
                                                           ("max", OWL.maxCardinality),
                                                           ("exact", OWL.cardinality),
                                                           ("min_qualified", OWL.minQualifiedCardinality),
                                                           ("max_qualified", OWL.maxQualifiedCardinality),
                                                           ("exact_qualified", OWL.qualifiedCardinality)):
                                cardinalities = list(self.graph.objects(restriction, predicate))
                                for cardinality in cardinalities:
                                    constraint = f"{label_name} cardinality {cardinality} on {on_property}"
                                    on_class = next(self.graph.objects(restriction, OWL.onClass), None)
                                    if on_class:
                                        constraint += f" qualified by {on_class}"
                                    constraints.append(constraint)
                candidates.append((score, SemanticTerm(
                    uri=str(uri), term_type=kind, local_name=local, label=label,
                    definition=definition, domain=domains, range=ranges,
                    parents=parents, characteristics=characteristics,
                    constraints=constraints, matched_terms=matches,
                )))
        candidates.sort(key=lambda item: (-item[0], item[1].local_name.lower()))
        selected = [item[1] for item in candidates[:max_terms]]
        return SemanticCapsule(
            query=query,
            ontology_uri=str(self.ontology_uri),
            ontology_name=self.name,
            terms=selected,
            omitted_term_count=max(0, len(candidates) - len(selected)),
            estimated_tokens=max(1, sum(len(t.model_dump_json()) for t in selected) // 4),
            instructions=[
                "Use only the supplied ontology terms and relationships.",
                "Do not invent classes, properties, identifiers or business definitions.",
                "Respect property domains and ranges; ask for clarification when the question is ambiguous.",
                "Treat missing terms as unknown, not as permission to create new schema.",
            ],
        )
