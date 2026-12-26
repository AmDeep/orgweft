"""Command-line interface for local OrgWeft workflows."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rdflib import Graph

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
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "ontology-validate":
        graph = Graph()
        graph.parse(args.file, format=args.format)
        print(json.dumps({"valid_rdf": True, "triple_count": len(graph)}, indent=2))
        return 0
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
