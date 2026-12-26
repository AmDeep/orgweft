"""OrgWeft: ontology-first context and knowledge infrastructure."""

from importlib.metadata import PackageNotFoundError, version

from orgweft.context import ContextCompiler
from orgweft.governance import ScopePolicy
from orgweft.ingest import IngestionPipeline, IngestionResult
from orgweft.insights import InsightEngine
from orgweft.models import (
    AccessContext,
    AssertionRecord,
    ContextBundle,
    EntityRecord,
    EventRecord,
    EvidenceRecord,
    ExtractionProposal,
    InsightRecord,
    ProposalStatus,
    QueryPlan,
    SemanticCapsule,
    SourceDocument,
    SourceRecord,
)
from orgweft.ontology import OntologyManager
from orgweft.query import QueryCompiler
from orgweft.retrieve import lexical_score, rank_texts
from orgweft.storage import SQLiteStore

try:
    __version__ = version("orgweft")
except PackageNotFoundError:
    __version__ = "0.1.0a3"

__all__ = [
    "AccessContext",
    "AssertionRecord",
    "ContextBundle",
    "ContextCompiler",
    "EntityRecord",
    "EventRecord",
    "EvidenceRecord",
    "ExtractionProposal",
    "IngestionPipeline",
    "IngestionResult",
    "InsightEngine",
    "InsightRecord",
    "OntologyManager",
    "QueryCompiler",
    "QueryPlan",
    "ProposalStatus",
    "ScopePolicy",
    "SQLiteStore",
    "SemanticCapsule",
    "SourceDocument",
    "SourceRecord",
    "__version__",
    "lexical_score",
    "rank_texts",
]
