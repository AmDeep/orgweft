"""OrgWeft: ontology-first context and knowledge infrastructure."""

from importlib.metadata import PackageNotFoundError, version

from orgweft.competency import (
    CQExecutionResult,
    CQFinding,
    CQFixture,
    CQFixtureTriple,
    CQHierarchyRequirement,
    CQPropertyRequirement,
    CQQualityGate,
    CQQuery,
    CQRequirement,
    CQTrace,
    CompetencyQuestion,
    CompetencyQuestionSuite,
    OntologyQualityReport,
    evaluate_competency_suite,
)
from orgweft.context import ContextCompiler
from orgweft.governance import ScopePolicy
from orgweft.ingest import IngestionPipeline, IngestionResult
from orgweft.insights import InsightEngine
from orgweft.models import (
    AccessLabelMatchMode,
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
    SemanticIRFilter,
    SemanticQueryIR,
    SemanticCapsule,
    SourceDocument,
    SourceRecord,
)
from orgweft.ontology import OntologyManager
from orgweft.query import QueryCompiler
from orgweft.retrieve import lexical_score, rank_texts
from orgweft.reasoning import OWLProfile, ReasonerCapabilities, UnsupportedReasonerAdapter
from orgweft.storage import SQLiteStore

try:
    __version__ = version("orgweft")
except PackageNotFoundError:
    __version__ = "0.1.0a3"

__all__ = [
    "AccessLabelMatchMode",
    "AccessContext",
    "AssertionRecord",
    "CQExecutionResult",
    "CQFinding",
    "CQFixture",
    "CQFixtureTriple",
    "CQHierarchyRequirement",
    "CQPropertyRequirement",
    "CQQualityGate",
    "CQQuery",
    "CQRequirement",
    "CQTrace",
    "CompetencyQuestion",
    "CompetencyQuestionSuite",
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
    "OntologyQualityReport",
    "OWLProfile",
    "QueryCompiler",
    "QueryPlan",
    "SemanticIRFilter",
    "SemanticQueryIR",
    "ProposalStatus",
    "ScopePolicy",
    "ReasonerCapabilities",
    "UnsupportedReasonerAdapter",
    "SQLiteStore",
    "SemanticCapsule",
    "SourceDocument",
    "SourceRecord",
    "__version__",
    "lexical_score",
    "rank_texts",
    "evaluate_competency_suite",
]
