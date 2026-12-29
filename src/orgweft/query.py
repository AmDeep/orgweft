"""Typed, constrained RDF triple-pattern query execution."""

from __future__ import annotations

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF
from rdflib.term import Node

from orgweft.models import QueryPlan, QueryResult


class QueryPlanError(ValueError):
    """Raised when a typed query plan violates ontology constraints."""


class QueryCompiler:
    """Validate typed conjunctive graph patterns and execute without raw query strings.

    Every pattern must name an ontology-declared predicate. Variables can connect
    patterns into multi-hop joins. Arbitrary SPARQL text is never accepted.
    """

    def __init__(self, graph: Graph) -> None:
        self.graph = graph

    def validate(self, plan: QueryPlan) -> list[str]:
        errors: list[str] = []
        known_properties = set(self.graph.subjects(RDF.type, OWL.ObjectProperty))
        known_properties.update(self.graph.subjects(RDF.type, OWL.DatatypeProperty))
        for index, pattern in enumerate(plan.patterns):
            if URIRef(pattern.predicate_uri) not in known_properties:
                errors.append(f"patterns[{index}]: predicate is not a declared ontology property: {pattern.predicate_uri}")
            if pattern.subject_uri and pattern.subject_var:
                errors.append(f"patterns[{index}]: specify subject_uri or subject_var, not both")
            object_constraints = sum(value is not None for value in (
                pattern.object_uri, pattern.object_literal, pattern.object_var
            ))
            if object_constraints > 1:
                errors.append(f"patterns[{index}]: specify only one object constraint")
        return errors

    def execute(self, plan: QueryPlan) -> QueryResult:
        errors = self.validate(plan)
        if errors:
            raise QueryPlanError("Invalid query plan: " + "; ".join(errors))

        bindings: list[dict[str, str]] = [{}]
        for pattern in plan.patterns:
            predicate = URIRef(pattern.predicate_uri)
            next_bindings: list[dict[str, str]] = []
            for binding in bindings:
                subject: Node | None = (
                    URIRef(pattern.subject_uri) if pattern.subject_uri else None
                )
                if pattern.subject_var and pattern.subject_var in binding:
                    subject = URIRef(binding[pattern.subject_var])
                object_term: Node | None
                if pattern.object_uri:
                    object_term = URIRef(pattern.object_uri)
                elif pattern.object_literal is not None:
                    object_term = Literal(pattern.object_literal)
                elif pattern.object_var and pattern.object_var in binding:
                    object_term = URIRef(binding[pattern.object_var])
                else:
                    object_term = None
                for subj, pred, obj in self.graph.triples((subject, predicate, object_term)):
                    candidate = dict(binding)
                    if pattern.subject_var:
                        value = str(subj)
                        previous = candidate.get(pattern.subject_var)
                        if previous is not None and previous != value:
                            continue
                        candidate[pattern.subject_var] = value
                    if pattern.object_var:
                        value = str(obj)
                        previous = candidate.get(pattern.object_var)
                        if previous is not None and previous != value:
                            continue
                        candidate[pattern.object_var] = value
                    if candidate not in next_bindings:
                        next_bindings.append(candidate)
                    if len(next_bindings) > plan.limit:
                        break
                if len(next_bindings) > plan.limit:
                    break
            bindings = next_bindings
            if not bindings:
                break

        was_truncated = len(bindings) > plan.limit
        bindings = bindings[:plan.limit]
        output: list[tuple[str, str, str]] = []
        for binding in bindings:
            for pattern in plan.patterns:
                if pattern.subject_uri:
                    subject_term: Node | None = URIRef(pattern.subject_uri)
                elif pattern.subject_var:
                    subject_term = URIRef(binding[pattern.subject_var])
                else:
                    subject_term = None
                predicate_term = URIRef(pattern.predicate_uri)
                if pattern.object_uri:
                    object_term = URIRef(pattern.object_uri)
                elif pattern.object_literal is not None:
                    object_term = Literal(pattern.object_literal)
                elif pattern.object_var:
                    object_term = URIRef(binding[pattern.object_var])
                else:
                    object_term = None
                for triple in self.graph.triples(
                    (subject_term, predicate_term, object_term)
                ):
                    rendered = (
                        str(triple[0]),
                        str(triple[1]),
                        str(triple[2]),
                    )
                    if rendered not in output:
                        output.append(rendered)
                    if len(output) > plan.limit:
                        was_truncated = True
                        break
                if len(output) > plan.limit:
                    break
            if len(output) > plan.limit:
                break
        output = output[:plan.limit]
        return QueryResult(
            question=plan.question, triples=output, bindings=bindings,
            truncated=was_truncated,
        )
