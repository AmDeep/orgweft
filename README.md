# OrgWeft

**Ontology-first context and knowledge infrastructure for enterprise AI.**

OrgWeft is an open-source Python foundation for building organization-aware semantic systems. It combines standards-based ontology authoring with source-linked events and assertions, temporal metadata, permission-aware context retrieval, ontology-derived semantic capsules, typed query plans, and conservative insight detection.

> **Alpha software:** this release is a functional foundation, not a complete enterprise knowledge platform. It provides deterministic building blocks and extension points. It does not claim full OWL 2 DL reasoning, automatic high-quality fact extraction, production-grade identity management, or universal connector support.

## What is included

- **Ontology authoring:** create RDF/OWL classes, object and datatype properties, individuals, relationships, restrictions, and serialized ontologies using RDFLib.
- **Standards compatibility:** RDF, RDFS, OWL vocabulary, Turtle, RDF/XML, JSON-LD and optional SHACL validation.
- **Knowledge capture:** persist source records, ingestion events, entities, assertions and evidence spans in SQLite, with a connector-ready document contract.
- **Temporal facts:** preserve valid time and recorded time independently.
- **Tenant and label filtering:** scope records by tenant and access labels before they enter context bundles.
- **Context compiler:** keyword-ranked evidence and assertion retrieval with a token budget.
- **Semantic capsules:** expose relevant ontology terms and constraints to an LLM or agent without sending the entire ontology.
- **Typed query plans:** validate and execute constrained triple-pattern queries against an RDF graph. No arbitrary model-generated SPARQL is executed.
- **Insights:** identify repeated independently evidenced assertions and potentially conflicting current assertions. These are flagged as signals, not causal conclusions.
- **Interfaces:** Python API, command-line interface and optional FastAPI endpoints.
- **Governance helpers:** deterministic tenant and access-label scope policy checks.
- **Lexical retrieval helpers:** provider-independent query-to-text scoring and ranking.
- **Executable competency questions:** deterministic checks for declared ontology structure, typed RDF fixtures, and query behavior, with answerability reported separately.

## Install

```bash
python -m pip install orgweft
```

- [PyPI project](https://pypi.org/project/orgweft/)
- [TestPyPI project](https://test.pypi.org/project/orgweft/)

For development:

```bash
git clone https://github.com/AmDeep/orgweft.git
cd orgweft
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev,shacl,api]"
```

## Quick start

```python
from datetime import datetime, timezone

from orgweft import (
    AccessContext,
    AssertionRecord,
    ContextCompiler,
    EvidenceRecord,
    IngestionPipeline,
    OntologyManager,
    SQLiteStore,
)

# 1. Create a small formal ontology.
ontology = OntologyManager(
    base_uri="https://example.com/acme/ontology/",
    name="Acme Enterprise Ontology",
)
project = ontology.add_class("Project", label="Project")
person = ontology.add_class("Person", label="Person")
ontology.add_object_property(
    "ownsProject", domain=person, range=project,
    label="owns project",
)

# 2. Capture a source document. Raw source content is preserved.
store = SQLiteStore(".orgweft/orgweft.sqlite3")
pipeline = IngestionPipeline(store)
result = pipeline.ingest_text(
    "The engineering team approved Project Atlas for the Q2 delivery cycle.",
    source_uri="file:///workspace/project-notes.md",
    source_type="markdown",
    title="Project notes",
    tenant_id="acme",
    access_labels=["internal"],
)

# 3. Attach an explicitly reviewed assertion to source evidence.
evidence = EvidenceRecord(
    tenant_id="acme",
    source_id=result.source.source_id,
    event_id=result.event.event_id,
    quote="The engineering team approved Project Atlas",
    start_char=0,
    end_char=48,
)
store.add_evidence(evidence)

assertion = AssertionRecord(
    tenant_id="acme",
    subject_id="project:atlas",
    predicate="status",
    object_value="approved",
    confidence=1.0,
    evidence_ids=[evidence.evidence_id],
    access_labels=["internal"],
    valid_from=datetime.now(timezone.utc),
)
store.add_assertion(assertion)

# 4. Compile context. Access labels are checked before returning content.
access = AccessContext(tenant_id="acme", allowed_labels={"internal"})
bundle = ContextCompiler(store).compile(
    "What is the approval status of Project Atlas?",
    access=access,
    token_budget=1200,
)
print(bundle.model_dump_json(indent=2))

# 5. Build a compact ontology context package for an LLM.
capsule = ontology.build_semantic_capsule(
    "Which person owns a project?", max_terms=12
)
print(capsule.model_dump_json(indent=2))

store.close()
```

The example deliberately creates the assertion explicitly. OrgWeft does **not** automatically convert arbitrary prose into authoritative facts in this release. An extractor can propose assertions in a future integration, but assertions should retain evidence and a review/validation status.

## CLI

```bash
# Initialize a local database
orgweft init --db .orgweft/orgweft.sqlite3

# Ingest a text or Markdown file
orgweft ingest ./notes.md --db .orgweft/orgweft.sqlite3 --tenant acme --label internal

# Inspect counts
orgweft stats --db .orgweft/orgweft.sqlite3 --tenant acme

# Compile context
orgweft context "What changed in Project Atlas?" --db .orgweft/orgweft.sqlite3 --tenant acme --label internal

# Validate an RDF ontology file
orgweft ontology-validate ./ontology.ttl --format turtle

# Evaluate a versioned competency-question suite and write a JSON report
orgweft competency validate \
  examples/competency/ontology.ttl \
  --suite examples/competency/suite.json \
  --instances examples/competency/instances.ttl \
  --report build/competency-quality.json
```

## Optional capabilities

```bash
# SHACL validation and FastAPI service
python -m pip install "orgweft[shacl,api]"

# Start API (demo service; add real authentication before production exposure)
orgweft-api --host 127.0.0.1 --port 8000
# Use: orgweft-api --help, to see all options
```

The API exposes `/health`, `/events`, `/context` and `/stats`. Tenant and access-label headers are useful for local integration tests, but **they are not authentication**. Do not expose the demo API to an untrusted network without an authentication and authorization layer.

## Core design rules

1. **Evidence before inference:** derived assertions carry source evidence; raw source events remain separately stored.
2. **No silent fact overwrite:** assertions are append-oriented and preserve valid-time and recorded-time metadata.
3. **Ontology is authoritative:** LLMs may propose a plan or schema change, but deterministic code validates it.
4. **Adaptive retrieval:** graph, lexical and vector retrieval should be selected by query type; this starter implements lexical/context retrieval and RDF triple-pattern execution.
5. **Security before prompting:** tenant and access-label checks happen before context is returned. Production deployments still need a real identity provider and policy engine.
6. **Claims are typed:** repeated assertions and conflicts are signals requiring review, not proof of causality.

Access-label matching is explicit: the SQLite reference store defaults to `ALL_OF` (every record
label is required), while `ANY_OF` is available only for applications whose labels represent
alternative audiences. Records without labels are denied in both modes. This is not authentication
or a production policy engine.

## Current limitations

- SQLite is a local reference backend, not a high-concurrency distributed event store.
- The ontology API authors common RDF/OWL constructs but does not implement the full OWL 2 DL specification or a complete reasoner.
- Competency evaluation currently checks explicit class/property declarations, direct domain/range statements, subclass paths, and typed query results; it does not measure comprehensive ontology quality or infer unsupported axioms.
- SHACL validation requires the optional `pyshacl` extra.
- Built-in context search is lexical, not a vector or learned ranker.
- The insight engine detects simple repetition and contradictions; it does not establish causal relationships.
- No production-ready Slack, Teams, SharePoint, CRM, ERP or email connectors are included yet.
- API header-based tenant and labels are a development convenience, not an authentication boundary.

See [ARCHITECTURE.md](docs/ARCHITECTURE.md), [COMPETENCY_QUESTIONS.md](docs/COMPETENCY_QUESTIONS.md), [GITHUB_SETUP.md](docs/GITHUB_SETUP.md), [RELEASING.md](docs/RELEASING.md), [SECURITY.md](SECURITY.md), [ROADMAP.md](ROADMAP.md), the [detailed engineering design memo](ORGWEFT_GITHUB_ROADMAP.md), and the [research references](docs/research/REFERENCES.md).

The current standards support boundary is documented in
[ONTOLOGY_CAPABILITY_MATRIX.md](docs/ONTOLOGY_CAPABILITY_MATRIX.md). It is intentionally more
conservative than the full standards roadmap.

## Development

```bash
python -m pip install -e ".[dev,shacl,api]"
pytest
ruff check .
python -m build
```

## License

MIT. See [LICENSE](LICENSE).
