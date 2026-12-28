"""Command-line interface for local OrgWeft workflows."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rdflib import Graph

from orgweft.competency import (
    CompetencyQuestionSuite,
    evaluate_competency_suite,
)
from orgweft.context import ContextCompiler
from orgweft.ingest import IngestionPipeline
from orgweft.models import AccessContext
from orgweft.storage import SQLiteStore


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="orgweft", description="OrgWeft knowledge infrastructure CLI")
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="Initialize a local OrgWeft SQLite database")
    init.add_argument("--db", default=".orgweft/orgweft.sqlite3")
    ingest = sub.add_parser("ingest", help="Capture a text/Markdown/JSON file as a source event")
    ingest.add_argument("file")
    ingest.add_argument("--db", default=".orgweft/orgweft.sqlite3")
    ingest.add_argument("--tenant", default="default")
    ingest.add_argument("--label", action="append", default=[])
    stats = sub.add_parser("stats", help="Show tenant-scoped record counts")
    stats.add_argument("--db", default=".orgweft/orgweft.sqlite3")
    stats.add_argument("--tenant", default="default")
    context = sub.add_parser("context", help="Compile permission-filtered context for a query")
    context.add_argument("query")
    context.add_argument("--db", default=".orgweft/orgweft.sqlite3")
    context.add_argument("--tenant", default="default")
    context.add_argument("--label", action="append", default=[])
    context.add_argument("--tokens", type=int, default=1500)
    validate = sub.add_parser("ontology-validate", help="Parse an RDF ontology and run basic checks")
    validate.add_argument("file")
    validate.add_argument("--format", default="turtle")
    competency = sub.add_parser("competency", help="Evaluate a versioned competency-question suite")
    competency_sub = competency.add_subparsers(dest="competency_command", required=True)
    cq_validate = competency_sub.add_parser(
        "validate", help="Check ontology structure and typed query plans"
    )
    cq_validate.add_argument("ontology")
    cq_validate.add_argument("--suite", required=True, help="Path to a JSON competency suite")
    cq_validate.add_argument("--instances", help="Optional RDF instance graph")
    cq_validate.add_argument("--format", default="turtle")
    cq_validate.add_argument("--instance-format", default="turtle")
    cq_validate.add_argument("--report", help="Optional path for the JSON quality report")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "ontology-validate":
        graph = Graph()
        graph.parse(args.file, format=args.format)
        print(json.dumps({"valid_rdf": True, "triple_count": len(graph)}, indent=2))
        return 0
    if args.command == "competency":
        ontology = Graph()
        ontology.parse(args.ontology, format=args.format)
        instance_graph = None
        if args.instances:
            instance_graph = Graph()
            instance_graph.parse(args.instances, format=args.instance_format)
        suite = CompetencyQuestionSuite.model_validate_json(
            Path(args.suite).read_text(encoding="utf-8")
        )
        report = evaluate_competency_suite(
            ontology,
            suite,
            instance_graph=instance_graph,
        )
        rendered = report.model_dump_json(indent=2)
        if args.report:
            report_path = Path(args.report)
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(rendered + "\n", encoding="utf-8")
        print(rendered)
        return report.exit_code
    with SQLiteStore(args.db) as store:
        if args.command == "init":
            print(f"Initialized OrgWeft database: {Path(args.db).resolve()}")
            return 0
        if args.command == "ingest":
            labels = set(args.label) if args.label else {"public"}
            result = IngestionPipeline(store).ingest_file(
                args.file, tenant_id=args.tenant, access_labels=labels
            )
            print(json.dumps({"source_id": result.source.source_id,
                              "event_id": result.event.event_id,
                              "inserted": result.inserted}, indent=2))
            return 0
        if args.command == "stats":
            print(json.dumps(store.stats(tenant_id=args.tenant), indent=2))
            return 0
        if args.command == "context":
            labels = set(args.label) if args.label else {"public"}
            bundle = ContextCompiler(store).compile(
                args.query,
                access=AccessContext(tenant_id=args.tenant, allowed_labels=labels),
                token_budget=args.tokens,
            )
            print(bundle.model_dump_json(indent=2))
            return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
