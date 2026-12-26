from orgweft import IngestionPipeline, SourceDocument
from orgweft.protocols import KnowledgeStore


def test_sqlite_store_implements_knowledge_store_protocol(store):
    assert isinstance(store, KnowledgeStore)


def test_normalized_connector_document_uses_ingestion_path(store):
    document = SourceDocument(
        source_uri="connector://demo/document-1",
        content="A document delivered by a connector.",
        source_type="connector",
        tenant_id="connector-tenant",
        access_labels={"public"},
    )
    result = IngestionPipeline(store).ingest_document(document)
    assert result.inserted is True
    assert result.event.content == document.content
