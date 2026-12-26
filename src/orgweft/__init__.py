"""OrgWeft: ontology-first context and knowledge infrastructure."""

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

__version__ = "0.1.0"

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
