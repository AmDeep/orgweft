"""Typed, constrained RDF triple-pattern query execution."""

from __future__ import annotations

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF
from rdflib.term import Node

from orgweft.models import QueryPlan, QueryResult, QueryTriple, RDFTermValue, TriplePattern


class QueryPlanError(ValueError):
    """Raised when a typed query plan violates ontology constraints."""


class QueryCompiler:
    """Validate typed conjunctive graph patterns and execute without raw query strings.

    Every pattern must name a predicate declared in ``schema_graph``. Variables can
    connect patterns into multi-hop joins. Matching runs only against ``graph``;
    arbitrary SPARQL text is never accepted.
    """

    def __init__(self, graph: Graph, *, schema_graph: Graph | None = None) -> None:
        self.graph = graph
        self.schema_graph = schema_graph if schema_graph is not None else graph

    def validate(self, plan: QueryPlan) -> list[str]:
        errors: list[str] = []
        object_properties = set(self.schema_graph.subjects(RDF.type, OWL.ObjectProperty))
        datatype_properties = set(self.schema_graph.subjects(RDF.type, OWL.DatatypeProperty))
        known_properties = object_properties | datatype_properties
        for index, pattern in enumerate(plan.patterns):
            predicate = URIRef(pattern.predicate_uri)
            if predicate in object_properties and predicate in datatype_properties:
                errors.append(f"patterns[{index}]: predicate cannot be both object and datatype property")
            if predicate not in known_properties:
                errors.append(f"patterns[{index}]: predicate is not a declared ontology property: {pattern.predicate_uri}")
            if (pattern.subject_uri is None) == (pattern.subject_var is None):
                errors.append(f"patterns[{index}]: specify exactly one subject selector")
            if pattern.object_literal is not None and predicate not in datatype_properties:
                errors.append(f"patterns[{index}]: object_literal requires a datatype property")
            if pattern.object_uri is not None and predicate not in object_properties:
                errors.append(f"patterns[{index}]: object_uri requires an object property")
            if pattern.object_language is not None:
                try:
                    self._literal_for_pattern(pattern)
                except ValueError:
                    errors.append(f"patterns[{index}]: object_language must be a valid language tag")
        return errors

    @staticmethod
    def _term_key(term: Node) -> tuple[str, str, str | None, str | None]:
        if isinstance(term, Literal):
            language = term.language.lower() if term.language else None
            datatype = (
                URIRef("http://www.w3.org/1999/02/22-rdf-syntax-ns#langString")
                if language
                else (term.datatype or URIRef("http://www.w3.org/2001/XMLSchema#string"))
            )
            return ("literal", str(term), str(datatype), language)
        if isinstance(term, BNode):
            return ("blank_node", str(term), None, None)
        return ("iri", str(term), None, None)

    @classmethod
    def _same_term(cls, left: Node, right: Node) -> bool:
        return cls._term_key(left) == cls._term_key(right)

    @classmethod
    def _term_value(cls, term: Node) -> RDFTermValue:
        if isinstance(term, Literal):
            language = term.language.lower() if term.language else None
            datatype = (
                URIRef("http://www.w3.org/1999/02/22-rdf-syntax-ns#langString")
                if language
                else (term.datatype or URIRef("http://www.w3.org/2001/XMLSchema#string"))
            )
            return RDFTermValue(
                term_type="literal",
                value=str(term),
                datatype_uri=str(datatype),
                language=language,
            )
        if isinstance(term, BNode):
            return RDFTermValue(term_type="blank_node", value=str(term))
        return RDFTermValue(term_type="iri", value=str(term))

    @staticmethod
    def _literal_for_pattern(pattern: TriplePattern) -> Literal:
        assert pattern.object_literal is not None
        if pattern.object_language is not None:
            return Literal(pattern.object_literal, lang=pattern.object_language, normalize=False)
        if pattern.object_datatype_uri is not None:
            return Literal(
                pattern.object_literal,
                datatype=URIRef(pattern.object_datatype_uri),
                normalize=False,
            )
        return Literal(pattern.object_literal, normalize=False)

    @classmethod
    def _object_term(cls, pattern: TriplePattern, binding: dict[str, Node]) -> Node | None:
        if pattern.object_uri is not None:
            return URIRef(pattern.object_uri)
        if pattern.object_literal is not None:
            return cls._literal_for_pattern(pattern)
        if pattern.object_var is not None:
            return binding.get(pattern.object_var)
        return None

    @classmethod
    def _binding_key(
        cls, binding: dict[str, Node]
    ) -> tuple[tuple[str, tuple[str, str, str | None, str | None]], ...]:
        return tuple(sorted((name, cls._term_key(value)) for name, value in binding.items()))

    def execute(self, plan: QueryPlan) -> QueryResult:
        errors = self.validate(plan)
        if errors:
            raise QueryPlanError("Invalid query plan: " + "; ".join(errors))

        object_properties = set(self.schema_graph.subjects(RDF.type, OWL.ObjectProperty))
        datatype_properties = set(self.schema_graph.subjects(RDF.type, OWL.DatatypeProperty))
        bindings: list[dict[str, Node]] = [{}]
        was_truncated = False
        for pattern in plan.patterns:
            predicate = URIRef(pattern.predicate_uri)
            next_bindings: list[dict[str, Node]] = []
            seen_bindings: set[
                tuple[tuple[str, tuple[str, str, str | None, str | None]], ...]
            ] = set()
            for binding in bindings:
                if pattern.subject_uri is not None:
                    subject: Node | None = URIRef(pattern.subject_uri)
                elif pattern.subject_var is not None:
                    subject = binding.get(pattern.subject_var)
                else:
                    subject = None
                if isinstance(subject, Literal):
                    continue
                object_term = self._object_term(pattern, binding)
                for subj, _, obj in self.graph.triples((subject, predicate, None)):
                    if pattern.object_var is not None:
                        if predicate in object_properties and isinstance(obj, Literal):
                            continue
                        if predicate in datatype_properties and not isinstance(obj, Literal):
                            continue
                    if object_term is not None and not self._same_term(obj, object_term):
                        continue
                    candidate = dict(binding)
                    if pattern.subject_var:
                        previous = candidate.get(pattern.subject_var)
                        if previous is not None and not self._same_term(previous, subj):
                            continue
                        candidate[pattern.subject_var] = subj
                    if pattern.object_var:
                        previous = candidate.get(pattern.object_var)
                        if previous is not None and not self._same_term(previous, obj):
                            continue
                        candidate[pattern.object_var] = obj
                    key = self._binding_key(candidate)
                    if key not in seen_bindings:
                        seen_bindings.add(key)
                        next_bindings.append(candidate)
                    if len(next_bindings) > plan.limit:
                        was_truncated = True
                        break
                if len(next_bindings) > plan.limit:
                    break
            bindings = next_bindings
            if not bindings:
                break

        if len(bindings) > plan.limit:
            was_truncated = True
        bindings = bindings[:plan.limit]
        output: list[tuple[str, str, str]] = []
        typed_output: list[QueryTriple] = []
        seen_output: set[tuple[tuple[str, str, str | None, str | None], ...]] = set()
        seen_rendered: set[tuple[str, str, str]] = set()
        for binding in bindings:
            for pattern in plan.patterns:
                render_subject: Node | None
                if pattern.subject_uri is not None:
                    render_subject = URIRef(pattern.subject_uri)
                elif pattern.subject_var is not None:
                    render_subject = binding.get(pattern.subject_var)
                else:
                    render_subject = None
                pred = URIRef(pattern.predicate_uri)
                render_object = self._object_term(pattern, binding)
                if isinstance(render_subject, Literal):
                    continue
                for triple in self.graph.triples((render_subject, pred, None)):
                    if render_object is not None and not self._same_term(triple[2], render_object):
                        continue
                    triple_key = tuple(self._term_key(part) for part in triple)
                    if triple_key not in seen_output:
                        seen_output.add(triple_key)
                        typed_output.append(
                            QueryTriple(
                                subject=self._term_value(triple[0]),
                                predicate=self._term_value(triple[1]),
                                object=self._term_value(triple[2]),
                            )
                        )
                    rendered = (str(triple[0]), str(triple[1]), str(triple[2]))
                    if rendered not in seen_rendered:
                        seen_rendered.add(rendered)
                        output.append(rendered)
                    if len(typed_output) > plan.limit:
                        was_truncated = True
                        break
                if len(typed_output) > plan.limit:
                    break
            if len(typed_output) > plan.limit:
                break
        output = output[:plan.limit]
        typed_output = typed_output[:plan.limit]
        typed_bindings = [
            {name: self._term_value(value) for name, value in binding.items()}
            for binding in bindings
        ]
        string_bindings = [
            {name: str(value) for name, value in binding.items()}
            for binding in bindings
        ]
        return QueryResult(
            question=plan.question,
            triples=output,
            bindings=string_bindings,
            typed_triples=typed_output,
            typed_bindings=typed_bindings,
            truncated=was_truncated,
        )
