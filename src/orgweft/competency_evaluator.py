"""Deterministic checks for competency questions and ontology quality gates."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version
from time import perf_counter
from typing import Literal

from rdflib import Graph, URIRef
from rdflib import __version__ as rdflib_version
from rdflib.namespace import OWL, RDF, RDFS
from rdflib.term import Identifier

from orgweft.competency_models import (
    _PROPERTY_CHARACTERISTICS,
    CQExecutionResult,
    CQFinding,
    CQFixtureTriple,
    CQTrace,
    CompetencyQuestion,
    CompetencyQuestionSuite,
    OntologyQualityReport,
)
from orgweft.query import QueryCompiler, QueryPlanError


def _declared_class(graph: Graph, class_uri: URIRef) -> bool:
    return (class_uri, RDF.type, OWL.Class) in graph or (
        class_uri,
        RDF.type,
        RDFS.Class,
    ) in graph


def _hierarchy_contains(graph: Graph, child: URIRef, ancestor: URIRef) -> bool:
    pending = [child]
    visited: set[Identifier] = set()
    while pending:
        current = pending.pop()
        if current == ancestor:
            return True
        if current in visited:
            continue
        visited.add(current)
        pending.extend(
            parent
            for parent in graph.objects(current, RDFS.subClassOf)
            if isinstance(parent, URIRef)
        )
    return False


def _merge_fixture(
    base: Graph | None,
    fixture_triples: list[CQFixtureTriple],
) -> Graph:
    graph = Graph()
    if base is not None:
        for prefix, namespace in base.namespaces():
            graph.bind(prefix, namespace)
        for triple in base:
            graph.add(triple)
    for fixture_triple in fixture_triples:
        graph.add(fixture_triple.as_triple())
    return graph


def _evaluate_question(
    ontology: Graph,
    suite_question: CompetencyQuestion,
    instance_graph: Graph | None,
) -> CQExecutionResult:
    started = perf_counter()
    findings: list[CQFinding] = []
    requirements = suite_question.requirements
    fixture = suite_question.fixture
    fixture_schema = fixture.schema_triples if fixture else []
    fixture_instances = fixture.instance_triples if fixture else []
    if fixture_schema:
        ontology = _merge_fixture(ontology, fixture_schema)
    if instance_graph is not None or fixture_instances:
        instance_graph = _merge_fixture(instance_graph, fixture_instances)

    for class_uri in requirements.required_classes:
        if not _declared_class(ontology, URIRef(class_uri)):
            findings.append(
                CQFinding(
                    code="CQ_MISSING_CLASS",
                    severity="error",
                    message=f"Required class is not declared: {class_uri}",
                    term_uri=class_uri,
                )
            )

    for requirement in requirements.required_properties:
        property_uri = URIRef(requirement.property_uri)
        required_rdf_type = (
            OWL.ObjectProperty
            if requirement.kind == "object_property"
            else OWL.DatatypeProperty
        )
        declared_types = set(ontology.objects(property_uri, RDF.type))
        if required_rdf_type not in declared_types:
            if not declared_types.intersection({OWL.ObjectProperty, OWL.DatatypeProperty}):
                findings.append(
                    CQFinding(
                        code="CQ_MISSING_PROPERTY",
                        severity="error",
                        message=f"Required property is not declared: {requirement.property_uri}",
                        term_uri=requirement.property_uri,
                    )
                )
            else:
                findings.append(
                    CQFinding(
                        code="CQ_WRONG_PROPERTY_KIND",
                        severity="error",
                        message=(
                            f"Expected {requirement.kind} for {requirement.property_uri}"
                        ),
                        term_uri=requirement.property_uri,
                    )
                )
        domain_matches = not requirement.domain_uri or (
            property_uri,
            RDFS.domain,
            URIRef(requirement.domain_uri),
        ) in ontology
        range_matches = not requirement.range_uri or (
            property_uri,
            RDFS.range,
            URIRef(requirement.range_uri),
        ) in ontology
        if not domain_matches and not range_matches:
            declared_domains = set(ontology.objects(property_uri, RDFS.domain))
            declared_ranges = set(ontology.objects(property_uri, RDFS.range))
            if (
                requirement.domain_uri
                and requirement.range_uri
                and URIRef(requirement.domain_uri) in declared_ranges
                and URIRef(requirement.range_uri) in declared_domains
            ):
                findings.append(
                    CQFinding(
                        code="CQ_RELATION_DIRECTION_MISMATCH",
                        severity="error",
                        message=(
                            f"Declared domain and range are reversed for "
                            f"{requirement.property_uri}"
                        ),
                        term_uri=requirement.property_uri,
                    )
                )
            else:
                if not domain_matches:
                    findings.append(
                        CQFinding(
                            code="CQ_DOMAIN_MISMATCH",
                            severity="error",
                            message=(
                                f"Required domain {requirement.domain_uri} is not declared "
                                f"for {requirement.property_uri}"
                            ),
                            term_uri=requirement.property_uri,
                        )
                    )
                if not range_matches:
                    findings.append(
                        CQFinding(
                            code="CQ_RANGE_MISMATCH",
                            severity="error",
                            message=(
                                f"Required range {requirement.range_uri} is not declared "
                                f"for {requirement.property_uri}"
                            ),
                            term_uri=requirement.property_uri,
                        )
                    )
        else:
            if not domain_matches:
                findings.append(
                    CQFinding(
                        code="CQ_DOMAIN_MISMATCH",
                        severity="error",
                        message=(
                            f"Required domain {requirement.domain_uri} is not declared "
                            f"for {requirement.property_uri}"
                        ),
                        term_uri=requirement.property_uri,
                    )
                )
            if not range_matches:
                findings.append(
                    CQFinding(
                        code="CQ_RANGE_MISMATCH",
                        severity="error",
                        message=(
                            f"Required range {requirement.range_uri} is not declared "
                            f"for {requirement.property_uri}"
                        ),
                        term_uri=requirement.property_uri,
                    )
                )

        for characteristic in requirement.required_characteristics:
            if (
                property_uri,
                RDF.type,
                _PROPERTY_CHARACTERISTICS[characteristic],
            ) not in ontology:
                findings.append(
                    CQFinding(
                        code="CQ_REQUIRED_AXIOM_MISSING",
                        severity="error",
                        message=(
                            f"Required {characteristic} characteristic is not declared "
                            f"for {requirement.property_uri}"
                        ),
                        term_uri=requirement.property_uri,
                    )
                )

    for constraint in requirements.hierarchy_constraints:
        if not _hierarchy_contains(
            ontology, URIRef(constraint.child_uri), URIRef(constraint.ancestor_uri)
        ):
            findings.append(
                CQFinding(
                    code="CQ_HIERARCHY_REQUIREMENT_MISSING",
                    severity="error",
                    message=(
                        f"{constraint.child_uri} is not a declared subclass of "
                        f"{constraint.ancestor_uri}"
                    ),
                    term_uri=constraint.child_uri,
                )
            )

    if suite_question.required_reasoning_profile:
        findings.append(
            CQFinding(
                code="CQ_UNSUPPORTED_REASONING_PROFILE",
                severity="unsupported",
                message=(
                    "No concrete reasoner is configured to evaluate profile "
                    f"{suite_question.required_reasoning_profile}"
                ),
            )
        )

    structural_failed = any(
        finding.severity == "error"
        and finding.code
        in {
            "CQ_MISSING_CLASS",
            "CQ_MISSING_PROPERTY",
            "CQ_WRONG_PROPERTY_KIND",
            "CQ_DOMAIN_MISMATCH",
            "CQ_RANGE_MISMATCH",
            "CQ_RELATION_DIRECTION_MISMATCH",
            "CQ_REQUIRED_AXIOM_MISSING",
            "CQ_HIERARCHY_REQUIREMENT_MISSING",
        }
        for finding in findings
    )
    query_adequacy: Literal["not_evaluated", "passed", "failed"] = "not_evaluated"
    answerability: Literal["not_evaluated", "answerable", "no_instance_data"] = "not_evaluated"
    matched_bindings: int | None = None

    if suite_question.query is not None:
        query_graph = instance_graph if instance_graph is not None else Graph()
        compiler = QueryCompiler(query_graph, schema_graph=ontology)
        try:
            query_result = compiler.execute(suite_question.query.plan)
        except QueryPlanError as exc:
            query_adequacy = "failed"
            findings.append(
                CQFinding(
                    code="CQ_QUERY_PLAN_INVALID",
                    severity="error",
                    message=str(exc),
                )
            )
        else:
            query_adequacy = "passed"
            matched_bindings = len(query_result.typed_bindings)
            if not query_result.typed_bindings:
                answerability = "no_instance_data"
                findings.append(
                    CQFinding(
                        code="CQ_NO_INSTANCE_DATA",
                        severity="warning",
                        message=(
                            "The ontology supports this query, but the supplied instance "
                            "graph returned no bindings"
                        ),
                    )
                )
            else:
                answerability = "answerable"
                binding_count = len(query_result.typed_bindings)
                below_minimum = (
                    suite_question.query.min_bindings is not None
                    and binding_count < suite_question.query.min_bindings
                )
                above_maximum = (
                    suite_question.query.max_bindings is not None
                    and binding_count > suite_question.query.max_bindings
                )
                if below_minimum or above_maximum:
                    query_adequacy = "failed"
                    minimum = (
                        suite_question.query.min_bindings
                        if suite_question.query.min_bindings is not None
                        else 0
                    )
                    maximum = (
                        suite_question.query.max_bindings
                        if suite_question.query.max_bindings is not None
                        else "unbounded"
                    )
                    findings.append(
                        CQFinding(
                            code="CQ_ANSWER_CARDINALITY_INVALID",
                            severity="error",
                            message=(
                                f"Query returned {binding_count} bindings; expected "
                                f"between {minimum} and {maximum}"
                            ),
                        )
                    )
                for binding_index, binding in enumerate(query_result.typed_bindings):
                    for variable in suite_question.query.required_variables:
                        if variable not in binding:
                            query_adequacy = "failed"
                            findings.append(
                                CQFinding(
                                    code="CQ_ANSWER_SHAPE_INVALID",
                                    severity="error",
                                    message=(
                                        f"Binding {binding_index} is missing required "
                                        f"variable {variable}"
                                    ),
                                )
                            )
                    for variable, expected_type in (
                        suite_question.query.expected_term_types.items()
                    ):
                        value = binding.get(variable)
                        if value is None or value.term_type != expected_type:
                            query_adequacy = "failed"
                            findings.append(
                                CQFinding(
                                    code="CQ_ANSWER_SHAPE_INVALID",
                                    severity="error",
                                    message=(
                                        f"Binding {binding_index} variable {variable} "
                                        f"must have term type {expected_type}"
                                    ),
                                )
                            )

    logical_unsupported = bool(suite_question.required_reasoning_profile)
    if structural_failed or query_adequacy == "failed":
        status: Literal["passed", "failed", "blocked"] = "failed"
    elif logical_unsupported:
        status = "blocked"
    else:
        status = "passed"

    query_predicates = (
        [pattern.predicate_uri for pattern in suite_question.query.plan.patterns]
        if suite_question.query
        else []
    )
    trace = CQTrace(
        cq_id=suite_question.cq_id,
        question_version=suite_question.version,
        question_status=suite_question.status,
        source_refs=suite_question.source_refs,
        class_uris=requirements.required_classes,
        property_uris=[
            requirement.property_uri for requirement in requirements.required_properties
        ],
        property_requirements=requirements.required_properties,
        hierarchy_constraints=requirements.hierarchy_constraints,
        query_predicates=query_predicates,
        fixture_schema_triples=len(fixture_schema),
        fixture_instance_triples=len(fixture_instances),
    )
    return CQExecutionResult(
        cq_id=suite_question.cq_id,
        question_version=suite_question.version,
        question_status=suite_question.status,
        status=status,
        structural_adequacy="failed" if structural_failed else "passed",
        logical_adequacy="unsupported" if logical_unsupported else "not_evaluated",
        query_adequacy=query_adequacy,
        answerability=answerability,
        matched_bindings=matched_bindings,
        runtime_ms=(perf_counter() - started) * 1000,
        trace=trace,
        findings=findings,
    )


def evaluate_competency_suite(
    ontology: Graph,
    suite: CompetencyQuestionSuite,
    *,
    instance_graph: Graph | None = None,
) -> OntologyQualityReport:
    """Evaluate declared structure and typed query plans without inventing a score."""
    results = [
        _evaluate_question(ontology, question, instance_graph)
        for question in suite.questions
    ]
    class_uris = set(ontology.subjects(RDF.type, OWL.Class))
    class_uris.update(ontology.subjects(RDF.type, RDFS.Class))
    object_properties = set(ontology.subjects(RDF.type, OWL.ObjectProperty))
    datatype_properties = set(ontology.subjects(RDF.type, OWL.DatatypeProperty))
    try:
        package_version = version("orgweft")
    except PackageNotFoundError:
        package_version = "source-tree"

    ontology_uris = sorted(
        str(subject)
        for subject in ontology.subjects(RDF.type, OWL.Ontology)
        if isinstance(subject, URIRef)
    )
    property_failure_codes = {
        "CQ_MISSING_PROPERTY",
        "CQ_WRONG_PROPERTY_KIND",
        "CQ_DOMAIN_MISMATCH",
        "CQ_RANGE_MISMATCH",
        "CQ_RELATION_DIRECTION_MISMATCH",
        "CQ_REQUIRED_AXIOM_MISSING",
    }
    all_findings = [finding for result in results for finding in result.findings]
    return OntologyQualityReport(
        suite_id=suite.suite_id,
        suite_version=suite.version,
        quality_gate=suite.quality_gate,
        ontology_uri=ontology_uris[0] if ontology_uris else None,
        raw_metrics={
            "triples": len(ontology),
            "declared_classes": len(class_uris),
            "declared_object_properties": len(object_properties),
            "declared_datatype_properties": len(datatype_properties),
            "competency_questions": len(suite.questions),
            "passed_questions": sum(result.status == "passed" for result in results),
            "failed_questions": sum(result.status == "failed" for result in results),
            "blocked_questions": sum(result.status == "blocked" for result in results),
            "class_requirement_checks": sum(
                len(question.requirements.required_classes) for question in suite.questions
            ),
            "class_requirement_failures": sum(
                finding.code == "CQ_MISSING_CLASS" for finding in all_findings
            ),
            "property_requirement_checks": sum(
                len(question.requirements.required_properties)
                for question in suite.questions
            ),
            "property_requirements_with_failures": len(
                {
                    (result.cq_id, finding.term_uri)
                    for result in results
                    for finding in result.findings
                    if finding.code in property_failure_codes
                }
            ),
            "property_characteristic_checks": sum(
                len(requirement.required_characteristics)
                for question in suite.questions
                for requirement in question.requirements.required_properties
            ),
            "property_characteristic_failures": sum(
                finding.code == "CQ_REQUIRED_AXIOM_MISSING" for finding in all_findings
            ),
            "hierarchy_requirement_checks": sum(
                len(question.requirements.hierarchy_constraints)
                for question in suite.questions
            ),
            "hierarchy_requirement_failures": sum(
                finding.code == "CQ_HIERARCHY_REQUIREMENT_MISSING"
                for finding in all_findings
            ),
            "query_plan_checks": sum(question.query is not None for question in suite.questions),
            "invalid_query_plans": sum(
                finding.code == "CQ_QUERY_PLAN_INVALID" for finding in all_findings
            ),
            "cardinality_constraints": sum(
                question.query is not None
                and (
                    question.query.min_bindings is not None
                    or question.query.max_bindings is not None
                )
                for question in suite.questions
            ),
            "cardinality_failures": sum(
                finding.code == "CQ_ANSWER_CARDINALITY_INVALID"
                for finding in all_findings
            ),
            "answerable_questions": sum(
                result.answerability == "answerable" for result in results
            ),
            "no_instance_data_questions": sum(
                result.answerability == "no_instance_data" for result in results
            ),
            "fixture_schema_triples": sum(
                len(question.fixture.schema_triples)
                for question in suite.questions
                if question.fixture
            ),
            "fixture_instance_triples": sum(
                len(question.fixture.instance_triples)
                for question in suite.questions
                if question.fixture
            ),
        },
        findings=all_findings,
        results=results,
        unsupported_checks=[
            "ontology consistency: no concrete reasoner is configured",
            "profile compliance: no profile checker is configured",
            "normalized aggregate score: intentionally not defined",
        ],
        tool_versions={"orgweft": package_version, "rdflib": rdflib_version},
    )
