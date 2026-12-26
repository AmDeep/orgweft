"""OrgWeft: ontology-first context and knowledge infrastructure."""

from importlib.metadata import PackageNotFoundError, version

from orgweft.context import ContextCompiler
from orgweft.ingest import IngestionPipeline, IngestionResult
from orgweft.insights import InsightEngine
from orgweft.models import (
    AccessContext,
    AssertionRecord,
    ContextBundle,
    EntityRecord,
    EventRecord,
    EvidenceRecord,
    InsightRecord,
    QueryPlan,
    SemanticCapsule,
    SourceDocument,
    SourceRecord,
)
from orgweft.ontology import OntologyManager
from orgweft.query import QueryCompiler
from orgweft.storage import SQLiteStore

try:
    __version__ = version("orgweft")
except PackageNotFoundError:
    __version__ = "0.1.0a2"

__all__ = [
    "AccessContext",
    "AssertionRecord",
    "ContextBundle",
    "ContextCompiler",
    "EntityRecord",
    "EventRecord",
    "EvidenceRecord",
    "IngestionPipeline",
    "IngestionResult",
    "InsightEngine",
    "InsightRecord",
    "OntologyManager",
    "QueryCompiler",
    "QueryPlan",
    "SQLiteStore",
    "SemanticCapsule",
    "SourceDocument",
    "SourceRecord",
    "__version__",
]
