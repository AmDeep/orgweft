import json
from pathlib import Path

import pytest
from pydantic import ValidationError
from rdflib import Graph, URIRef
from rdflib.namespace import OWL, RDF, RDFS

from orgweft.competency import (
    CQFixture,
    CQFixtureTriple,
    CQHierarchyRequirement,
    CQPropertyRequirement,
    CQQualityGate,
    CQQuery,
    CQRequirement,
    CompetencyQuestion,
    CompetencyQuestionSuite,
    evaluate_competency_suite,
)
from orgweft.cli import main
from orgweft.models import QueryPlan, TriplePattern
from orgweft.query import QueryCompiler, QueryPlanError


PERSON = URIRef("https://example.org/Person")
PROJECT = URIRef("https://example.org/Project")
OWNS = URIRef("https://example.org/owns")


def _ontology() -> Graph:
    graph = Graph()
    graph.add((URIRef("https://example.org/ontology"), RDF.type, OWL.Ontology))
    graph.add((PERSON, RDF.type, OWL.Class))
    graph.add((PROJECT, RDF.type, OWL.Class))
    graph.add((OWNS, RDF.type, OWL.ObjectProperty))
    graph.add((OWNS, RDFS.domain, PERSON))
    graph.add((OWNS, RDFS.range, PROJECT))
    return graph


def _instances() -> Graph:
    graph = Graph()
    alice = URIRef("https://example.org/alice")
    atlas = URIRef("https://example.org/atlas")
    graph.add((alice, RDF.type, PERSON))
    graph.add((atlas, RDF.type, PROJECT))
    graph.add((alice, OWNS, atlas))
    return graph


def _question(**updates) -> CompetencyQuestion:
    values = {
        "cq_id": "CQ-owns-project",
        "wording": "Which person owns each project?",
        "intent": "Find owners and their projects.",
        "domain": "project-management",
        "priority": 1,
        "source_refs": ["REQ-17"],
        "requirements": CQRequirement(
            required_classes=[str(PERSON), str(PROJECT)],
            required_properties=[
                CQPropertyRequirement(
                    property_uri=str(OWNS),
                    kind="object_property",
                    domain_uri=str(PERSON),
                    range_uri=str(PROJECT),
                )
            ],
        ),
        "query": CQQuery(
            plan=QueryPlan(
                question="Who owns a project?",
                patterns=[
                    TriplePattern(
                        subject_var="owner",
                        predicate_uri=str(OWNS),
                        object_var="project",
                    )
                ],
            ),
            required_variables=["owner", "project"],
            expected_term_types={"owner": "iri", "project": "iri"},
        ),
    }
    values.update(updates)
    return CompetencyQuestion(**values)


def _suite(question: CompetencyQuestion | None = None) -> CompetencyQuestionSuite:
    return CompetencyQuestionSuite(
        suite_id="example-project",
        version="1.0.0",
        questions=[question or _question()],
    )


def test_competency_suite_passes_structure_query_and_answerability():
    report = evaluate_competency_suite(_ontology(), _suite(), instance_graph=_instances())

    result = report.results[0]
    assert report.exit_code == 0
    assert report.raw_metrics["passed_questions"] == 1
    assert report.normalized_metrics == {}
    assert result.status == "passed"
    assert result.structural_adequacy == "passed"
    assert result.query_adequacy == "passed"
    assert result.answerability == "answerable"
    assert result.matched_bindings == 1
    assert report.raw_metrics["class_requirement_checks"] == 2
    assert report.raw_metrics["class_requirement_failures"] == 0
    assert report.raw_metrics["property_requirement_checks"] == 1
    assert report.raw_metrics["property_requirements_with_failures"] == 0
    assert report.raw_metrics["query_plan_checks"] == 1
    assert report.raw_metrics["answerable_questions"] == 1
    assert result.trace.source_refs == ["REQ-17"]
    assert result.trace.class_uris == [str(PERSON), str(PROJECT)]
    assert result.trace.property_requirements[0].kind == "object_property"
    assert "normalized aggregate score: intentionally not defined" in report.unsupported_checks


def test_no_instance_data_does_not_fail_ontology_adequacy():
    query = _question().query
    assert query is not None
    question = _question(query=CQQuery(plan=query.plan, min_bindings=1))
    report = evaluate_competency_suite(
        _ontology(),
        _suite(question),
        instance_graph=Graph(),
    )

    result = report.results[0]
    assert report.exit_code == 0
    assert result.status == "passed"
    assert result.structural_adequacy == "passed"
    assert result.query_adequacy == "passed"
    assert result.answerability == "no_instance_data"
    assert any(finding.code == "CQ_NO_INSTANCE_DATA" for finding in result.findings)
    assert not any(
        finding.code == "CQ_ANSWER_CARDINALITY_INVALID" for finding in result.findings
    )


def test_query_cardinality_is_checked_when_data_is_present():
    query = _question().query
    assert query is not None
    question = _question(query=CQQuery(plan=query.plan, min_bindings=2))
    report = evaluate_competency_suite(
        _ontology(),
        _suite(question),
        instance_graph=_instances(),
    )

    assert report.exit_code == 1
    assert report.results[0].answerability == "answerable"
    assert report.results[0].query_adequacy == "failed"
    assert report.raw_metrics["cardinality_constraints"] == 1
    assert report.raw_metrics["cardinality_failures"] == 1
    assert any(
        finding.code == "CQ_ANSWER_CARDINALITY_INVALID"
        for finding in report.results[0].findings
    )


def test_incomplete_ontology_reports_specific_structural_and_query_failures():
    question = _question(
        requirements=CQRequirement(
            required_classes=["https://example.org/NotDeclared"],
            required_properties=[
                CQPropertyRequirement(
                    property_uri=str(OWNS),
                    kind="datatype_property",
                    domain_uri=str(PROJECT),
                    range_uri="http://www.w3.org/2001/XMLSchema#string",
                    required_characteristics=["functional"],
                ),
                CQPropertyRequirement(
                    property_uri="https://example.org/missingProperty",
                    kind="object_property",
                ),
            ],
            hierarchy_constraints=[
                CQHierarchyRequirement(
                    child_uri=str(PROJECT),
                    ancestor_uri=str(PERSON),
                )
            ],
        ),
        query=CQQuery(
            plan=QueryPlan(
                question="Use an undeclared predicate.",
                patterns=[
                    TriplePattern(
                        subject_var="subject",
                        predicate_uri="https://example.org/unknown",
                        object_var="object",
                    )
                ],
            )
        ),
    )

    report = evaluate_competency_suite(_ontology(), _suite(question))

    codes = {finding.code for finding in report.results[0].findings}
    assert report.exit_code == 1
    assert report.results[0].status == "failed"
    assert report.raw_metrics["property_characteristic_checks"] == 1
    assert report.raw_metrics["property_characteristic_failures"] == 1
    assert {
        "CQ_MISSING_CLASS",
        "CQ_WRONG_PROPERTY_KIND",
        "CQ_DOMAIN_MISMATCH",
        "CQ_RANGE_MISMATCH",
        "CQ_MISSING_PROPERTY",
        "CQ_REQUIRED_AXIOM_MISSING",
        "CQ_HIERARCHY_REQUIREMENT_MISSING",
    }.issubset(codes)
    assert "CQ_QUERY_PLAN_INVALID" in codes


def test_unsupported_reasoning_is_blocked_not_reported_as_passed():
    question = _question(required_reasoning_profile="OWL 2 RL")
    report = evaluate_competency_suite(_ontology(), _suite(question))

    assert report.exit_code == 1
    assert report.results[0].status == "blocked"
    assert report.results[0].logical_adequacy == "unsupported"
    assert any(
        finding.code == "CQ_UNSUPPORTED_REASONING_PROFILE"
        for finding in report.results[0].findings
    )


def test_suite_quality_gate_thresholds_control_ci_exit_code():
    failing_question = _question(
        query=None,
        requirements=CQRequirement(
            required_classes=["https://example.org/NotDeclared"]
        ),
    )
    default_report = evaluate_competency_suite(
        _ontology(),
        _suite(failing_question),
    )
    allowed_suite = CompetencyQuestionSuite(
        suite_id="threshold-example",
        version="2",
        questions=[failing_question],
        quality_gate=CQQualityGate(max_failed_questions=1),
    )
    allowed_report = evaluate_competency_suite(_ontology(), allowed_suite)

    assert default_report.exit_code == 1
    assert allowed_report.results[0].status == "failed"
    assert allowed_report.quality_gate_passed is True
    assert allowed_report.exit_code == 0


def test_warning_threshold_can_fail_a_gate_without_failing_the_question():
    query = _question().query
    assert query is not None
    question = _question(query=query)
    suite = CompetencyQuestionSuite(
        suite_id="warning-threshold",
        version="1",
        questions=[question],
        quality_gate=CQQualityGate(max_warning_findings=0),
    )

    report = evaluate_competency_suite(_ontology(), suite, instance_graph=Graph())

    assert report.results[0].status == "passed"
    assert report.quality_gate_passed is False
    assert report.exit_code == 1


def test_query_answer_shape_uses_typed_rdf_bindings():
    question = _question(
        query=CQQuery(
            plan=QueryPlan(
                question="Who owns a project?",
                patterns=[
                    TriplePattern(
                        subject_var="owner",
                        predicate_uri=str(OWNS),
                        object_var="project",
                    )
                ],
            ),
            expected_term_types={"project": "literal"},
        )
    )
    result = evaluate_competency_suite(
        _ontology(),
        _suite(question),
        instance_graph=_instances(),
    ).results[0]

    assert result.status == "failed"
    assert result.query_adequacy == "failed"
    assert any(finding.code == "CQ_ANSWER_SHAPE_INVALID" for finding in result.findings)


def test_reversed_property_domain_and_range_get_a_direction_finding():
    reversed_ontology = _ontology()
    reversed_ontology.remove((OWNS, RDFS.domain, PERSON))
    reversed_ontology.remove((OWNS, RDFS.range, PROJECT))
    reversed_ontology.add((OWNS, RDFS.domain, PROJECT))
    reversed_ontology.add((OWNS, RDFS.range, PERSON))
    question = _question(query=None)

    result = evaluate_competency_suite(
        reversed_ontology,
        _suite(question),
    ).results[0]

    assert result.status == "failed"
    assert any(
        finding.code == "CQ_RELATION_DIRECTION_MISMATCH"
        for finding in result.findings
    )


def test_typed_per_question_fixture_can_supply_schema_and_answer_data():
    fixture = CQFixture(
        schema_triples=[
            CQFixtureTriple(
                subject_value=str(PERSON),
                predicate_uri=str(RDF.type),
                object_kind="iri",
                object_value=str(OWL.Class),
            ),
            CQFixtureTriple(
                subject_value=str(PROJECT),
                predicate_uri=str(RDF.type),
                object_kind="iri",
                object_value=str(OWL.Class),
            ),
            CQFixtureTriple(
                subject_value=str(OWNS),
                predicate_uri=str(RDF.type),
                object_kind="iri",
                object_value=str(OWL.ObjectProperty),
            ),
            CQFixtureTriple(
                subject_value=str(OWNS),
                predicate_uri=str(RDFS.domain),
                object_kind="iri",
                object_value=str(PERSON),
            ),
            CQFixtureTriple(
                subject_value=str(OWNS),
                predicate_uri=str(RDFS.range),
                object_kind="iri",
                object_value=str(PROJECT),
            ),
            CQFixtureTriple(
                subject_value=str(OWNS),
                predicate_uri=str(RDF.type),
                object_kind="iri",
                object_value=str(OWL.FunctionalProperty),
            ),
        ],
        instance_triples=[
            CQFixtureTriple(
                subject_value="https://example.org/fixture-alice",
                predicate_uri=str(RDF.type),
                object_kind="iri",
                object_value=str(PERSON),
            ),
            CQFixtureTriple(
                subject_value="https://example.org/fixture-atlas",
                predicate_uri=str(RDF.type),
                object_kind="iri",
                object_value=str(PROJECT),
            ),
            CQFixtureTriple(
                subject_value="https://example.org/fixture-alice",
                predicate_uri=str(OWNS),
                object_kind="iri",
                object_value="https://example.org/fixture-atlas",
            ),
        ],
    )
    requirements = CQRequirement(
        required_classes=[str(PERSON), str(PROJECT)],
        required_properties=[
            CQPropertyRequirement(
                property_uri=str(OWNS),
                kind="object_property",
                domain_uri=str(PERSON),
                range_uri=str(PROJECT),
                required_characteristics=["functional"],
            )
        ],
    )
    question = _question(fixture=fixture, requirements=requirements)

    report = evaluate_competency_suite(Graph(), _suite(question))
    result = report.results[0]

    assert report.exit_code == 0
    assert result.status == "passed"
    assert result.answerability == "answerable"
    assert report.raw_metrics["fixture_schema_triples"] == 6
    assert report.raw_metrics["fixture_instance_triples"] == 3
    assert result.trace.fixture_schema_triples == 6
    assert result.trace.fixture_instance_triples == 3


def test_fixture_rejects_literal_metadata_on_nonliteral_terms():
    with pytest.raises(ValidationError, match="only valid for literal"):
        CQFixtureTriple(
            subject_value="https://example.org/subject",
            predicate_uri="https://example.org/predicate",
            object_kind="iri",
            object_value="https://example.org/object",
            language="en",
        )


def test_datatype_property_rejects_object_property_characteristics():
    with pytest.raises(ValidationError, match="only support the functional"):
        CQPropertyRequirement(
            property_uri="https://example.org/value",
            kind="datatype_property",
            required_characteristics=["transitive"],
        )


def test_query_compiler_separates_schema_validation_from_instance_execution():
    schema = _ontology()
    data = _instances()
    plan = _question().query.plan

    with pytest.raises(QueryPlanError, match="not a declared ontology property"):
        QueryCompiler(data).execute(plan)

    result = QueryCompiler(data, schema_graph=schema).execute(plan)
    assert len(result.triples) == 1
    assert len(result.typed_bindings) == 1


def test_competency_suite_rejects_duplicate_ids_and_raw_query_text():
    with pytest.raises(ValidationError, match="unique"):
        CompetencyQuestionSuite(
            suite_id="duplicate",
            version="1",
            questions=[_question(), _question()],
        )

    query = _question().query
    assert query is not None
    with pytest.raises(ValidationError, match="min_bindings must not exceed"):
        CQQuery(plan=query.plan, min_bindings=2, max_bindings=1)

    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        CompetencyQuestion(
            cq_id="bad",
            wording="Question",
            intent="Intent",
            domain="example",
            query_string="SELECT * WHERE { ?s ?p ?o }",
        )


def test_competency_cli_emits_and_writes_machine_readable_report(tmp_path, capsys):
    ontology_path = tmp_path / "ontology.ttl"
    instances_path = tmp_path / "instances.ttl"
    suite_path = tmp_path / "suite.json"
    report_path = tmp_path / "reports" / "quality.json"
    _ontology().serialize(destination=str(ontology_path), format="turtle")
    _instances().serialize(destination=str(instances_path), format="turtle")
    suite_path.write_text(_suite().model_dump_json(indent=2), encoding="utf-8")

    exit_code = main(
        [
            "competency",
            "validate",
            str(ontology_path),
            "--suite",
            str(suite_path),
            "--instances",
            str(instances_path),
            "--report",
            str(report_path),
        ]
    )

    stdout_report = json.loads(capsys.readouterr().out)
    saved_report = json.loads(report_path.read_text(encoding="utf-8"))
    assert exit_code == 0
    assert stdout_report == saved_report
    assert stdout_report["quality_gate_passed"] is True
    assert saved_report["results"][0]["answerability"] == "answerable"


def test_reference_competency_example_runs(tmp_path, capsys):
    repository = Path(__file__).resolve().parents[1]
    report_path = tmp_path / "quality.json"

    exit_code = main(
        [
            "competency",
            "validate",
            str(repository / "examples/competency/ontology.ttl"),
            "--suite",
            str(repository / "examples/competency/suite.json"),
            "--instances",
            str(repository / "examples/competency/instances.ttl"),
            "--report",
            str(report_path),
        ]
    )

    assert exit_code == 0
    assert json.loads(capsys.readouterr().out)["results"][0]["status"] == "passed"
    assert json.loads(report_path.read_text(encoding="utf-8"))["suite_id"] == "orgweft-demo"
