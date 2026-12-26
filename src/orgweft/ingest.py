"""Idempotent ingestion of text and local text/Markdown files."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime
from typing import Any
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

from orgweft.models import EventRecord, SourceDocument, SourceRecord
from orgweft.protocols import KnowledgeStore


class IngestionPipeline:
    def __init__(self, store: KnowledgeStore) -> None:
        self.store = store

    def ingest_text(
        self,
        text: str,
        *,
        source_uri: str,
        source_type: str = "text",
        title: str | None = None,
        tenant_id: str = "default",
        access_labels: set[str] | None = None,
        occurred_at: datetime | None = None,
        actor: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> "IngestionResult":
        if not text.strip():
            raise ValueError("Cannot ingest empty text")
        checksum = hashlib.sha256(text.encode("utf-8")).hexdigest()
        source_id = str(uuid5(NAMESPACE_URL, f"orgweft:{tenant_id}:{source_uri}"))
        labels = set(access_labels) if access_labels is not None else {"public"}
        source = SourceRecord(
            source_id=source_id,
            tenant_id=tenant_id,
            source_type=source_type,
            uri=source_uri,
            title=title,
            checksum=checksum,
            access_labels=labels,
            metadata=metadata or {},
        )
        self.store.add_source(source)
        event = EventRecord(
            tenant_id=tenant_id,
            source_id=source_id,
            event_type="document_captured",
            content=text,
            occurred_at=occurred_at,
            actor=actor,
            access_labels=set(labels),
            idempotency_key=f"{source_id}:{checksum}",
            metadata={"source_type": source_type, "source_checksum": checksum},
        )
        saved_event, inserted = self.store.add_event(event)
        return IngestionResult(source=source, event=saved_event, inserted=inserted)

    def ingest_document(self, document: SourceDocument) -> "IngestionResult":
        """Ingest a normalized connector document through the same idempotent path."""
        return self.ingest_text(
            document.content,
            source_uri=document.source_uri,
            source_type=document.source_type,
            title=document.title,
            tenant_id=document.tenant_id,
            access_labels=document.access_labels,
            occurred_at=document.occurred_at,
            actor=document.actor,
            metadata=document.metadata,
        )

    def ingest_file(
        self,
        path: str | Path,
        *,
        tenant_id: str = "default",
        access_labels: set[str] | None = None,
    ) -> "IngestionResult":
        file_path = Path(path)
        suffix = file_path.suffix.lower()
        if suffix not in {".txt", ".md", ".markdown", ".rst", ".csv", ".json"}:
            raise ValueError(f"Unsupported starter file type: {suffix or '<no extension>'}")
        text = file_path.read_text(encoding="utf-8")
        return self.ingest_text(
            text,
            source_uri=file_path.resolve().as_uri(),
            source_type=suffix.lstrip("."),
            title=file_path.name,
            tenant_id=tenant_id,
            access_labels=access_labels,
            metadata={"filename": file_path.name},
        )


@dataclass(frozen=True)
class IngestionResult:
    source: SourceRecord
    event: EventRecord
    inserted: bool
