from datetime import datetime, timezone

from orgweft import (
    AccessContext, AssertionRecord, ContextCompiler, EvidenceRecord,
    IngestionPipeline, OntologyManager, SQLiteStore,
)


def main() -> None:
    ontology = OntologyManager("https://example.org/acme/", "Acme")
    person = ontology.add_class("Person")
    project = ontology.add_class("Project")
    ontology.add_object_property("ownsProject", domain=person, range=project)

    with SQLiteStore(".orgweft/quickstart.sqlite3") as store:
        captured = IngestionPipeline(store).ingest_text(
            "The engineering team approved Project Atlas.",
            source_uri="file:///demo/project-notes.md", tenant_id="demo",
            access_labels={"internal"},
        )
        evidence = EvidenceRecord(
            tenant_id="demo", source_id=captured.source.source_id,
            event_id=captured.event.event_id, quote="approved Project Atlas",
            start_char=21, end_char=43, access_labels={"internal"},
        )
        store.add_evidence(evidence)
        store.add_assertion(AssertionRecord(
            tenant_id="demo", subject_id="project:atlas", predicate="status",
            object_value="approved", confidence=0.95, status="active",
            valid_from=datetime.now(timezone.utc), evidence_ids=[evidence.evidence_id],
            access_labels={"internal"},
        ))
        bundle = ContextCompiler(store).compile(
            "Project Atlas status",
            access=AccessContext(tenant_id="demo", allowed_labels={"internal"}),
        )
        print(bundle.model_dump_json(indent=2))
        print(ontology.build_semantic_capsule("person owns project").model_dump_json(indent=2))


if __name__ == "__main__":
    main()
