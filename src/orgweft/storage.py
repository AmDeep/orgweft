"""SQLite reference store for source-linked, tenant-scoped knowledge records."""

from __future__ import annotations

import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel

from orgweft.models import (
    AccessContext, AssertionRecord, AssertionStatus, EntityRecord, EventRecord,
    EvidenceRecord, ExtractionProposal, ProposalStatus, SourceRecord,
)


class StoreError(RuntimeError):
    """Raised when a storage invariant is violated."""


ModelT = TypeVar("ModelT", bound=BaseModel)


class SQLiteStore:
    """A simple SQLite backend intended for local use and adapter development."""

    def __init__(self, path: str | Path = ".orgweft/orgweft.sqlite3") -> None:
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(self.path, check_same_thread=False)
        self._connection.row_factory = sqlite3.Row
        self._lock = threading.RLock()
        with self._lock:
            self._connection.execute("PRAGMA foreign_keys = ON")
            if self.path != ":memory:":
                self._connection.execute("PRAGMA journal_mode = WAL")
            self._create_schema()

    def _create_schema(self) -> None:
        self._connection.executescript("""
        CREATE TABLE IF NOT EXISTS sources (
            source_id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL,
            checksum TEXT NOT NULL,
            payload TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_sources_tenant ON sources(tenant_id);
        CREATE TABLE IF NOT EXISTS events (
            event_id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL,
            source_id TEXT NOT NULL,
            idempotency_key TEXT,
            recorded_at TEXT NOT NULL,
            payload TEXT NOT NULL,
            UNIQUE(tenant_id, idempotency_key),
            FOREIGN KEY(source_id) REFERENCES sources(source_id)
        );
        CREATE INDEX IF NOT EXISTS idx_events_tenant ON events(tenant_id);
        CREATE TABLE IF NOT EXISTS entities (
            entity_id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL,
            normalized_name TEXT NOT NULL,
            payload TEXT NOT NULL,
            UNIQUE(tenant_id, normalized_name)
        );
        CREATE TABLE IF NOT EXISTS evidence (
            evidence_id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL,
            source_id TEXT NOT NULL,
            event_id TEXT,
            payload TEXT NOT NULL,
            FOREIGN KEY(source_id) REFERENCES sources(source_id)
        );
        CREATE INDEX IF NOT EXISTS idx_evidence_tenant ON evidence(tenant_id);
        CREATE TABLE IF NOT EXISTS assertions (
            assertion_id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL,
            subject_id TEXT NOT NULL,
            predicate TEXT NOT NULL,
            object_value TEXT,
            object_entity_id TEXT,
            valid_from TEXT,
            valid_to TEXT,
            recorded_at TEXT NOT NULL,
            status TEXT NOT NULL,
            payload TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_assertions_subject ON assertions(tenant_id, subject_id, predicate);
        CREATE INDEX IF NOT EXISTS idx_assertions_recorded ON assertions(tenant_id, recorded_at);
        CREATE TABLE IF NOT EXISTS extraction_proposals (
            proposal_id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL,
            source_id TEXT NOT NULL,
            source_revision TEXT NOT NULL,
            status TEXT NOT NULL,
            payload TEXT NOT NULL,
            FOREIGN KEY(source_id) REFERENCES sources(source_id)
        );
        CREATE INDEX IF NOT EXISTS idx_proposals_tenant ON extraction_proposals(tenant_id, status);
        """)
        self._connection.commit()

    @staticmethod
    def _dump(model: BaseModel) -> str:
        return model.model_dump_json()

    def add_source(self, source: SourceRecord) -> SourceRecord:
        """Insert or update a source without silently changing its access policy."""
        with self._lock:
            existing_row = self._connection.execute(
                "SELECT payload FROM sources WHERE source_id=? AND tenant_id=?",
                (source.source_id, source.tenant_id),
            ).fetchone()
            if existing_row:
                existing = SourceRecord.model_validate_json(existing_row["payload"])
                if source.access_labels != existing.access_labels:
                    raise StoreError(
                        "Source access labels changed; use update_source_policy() explicitly"
                    )
            self._connection.execute(
                "INSERT INTO sources(source_id, tenant_id, checksum, payload) VALUES(?,?,?,?) "
                "ON CONFLICT(source_id) DO UPDATE SET checksum=excluded.checksum, payload=excluded.payload",
                (source.source_id, source.tenant_id, source.checksum, self._dump(source)),
            )
            self._connection.commit()
        return source

    def update_source_policy(
        self, source_id: str, *, tenant_id: str, access_labels: set[str]
    ) -> SourceRecord:
        """Explicitly change source policy; linked events/evidence retain their own labels."""
        with self._lock:
            source = self.get_source(source_id, tenant_id=tenant_id)
            if source is None:
                raise StoreError("Source not found in the requested tenant")
            updated = source.model_copy(update={"access_labels": set(access_labels)})
            self._connection.execute(
                "UPDATE sources SET payload=? WHERE source_id=? AND tenant_id=?",
                (self._dump(updated), source_id, tenant_id),
            )
            self._connection.commit()
        return updated

    def get_source(self, source_id: str, *, tenant_id: str) -> SourceRecord | None:
        with self._lock:
            row = self._connection.execute(
                "SELECT payload FROM sources WHERE source_id=? AND tenant_id=?",
                (source_id, tenant_id),
            ).fetchone()
        return SourceRecord.model_validate_json(row["payload"]) if row else None

    def add_event(self, event: EventRecord) -> tuple[EventRecord, bool]:
        with self._lock:
            source = self.get_source(event.source_id, tenant_id=event.tenant_id)
            if not source:
                raise StoreError("Source must exist in the same tenant before adding an event")
            if not event.access_labels.issubset(source.access_labels):
                raise StoreError("Event access labels cannot be broader than its source")
            if event.idempotency_key:
                row = self._connection.execute(
                    "SELECT payload FROM events WHERE tenant_id=? AND idempotency_key=?",
                    (event.tenant_id, event.idempotency_key),
                ).fetchone()
                if row:
                    return EventRecord.model_validate_json(row["payload"]), False
            self._connection.execute(
                "INSERT INTO events(event_id,tenant_id,source_id,idempotency_key,recorded_at,payload) "
                "VALUES(?,?,?,?,?,?)",
                (event.event_id, event.tenant_id, event.source_id, event.idempotency_key,
                 event.recorded_at.isoformat(), self._dump(event)),
            )
            self._connection.commit()
        return event, True

    def add_entity(self, entity: EntityRecord) -> tuple[EntityRecord, bool]:
        normalized = " ".join(entity.canonical_name.casefold().split())
        with self._lock:
            row = self._connection.execute(
                "SELECT payload FROM entities WHERE tenant_id=? AND normalized_name=?",
                (entity.tenant_id, normalized),
            ).fetchone()
            if row:
                existing = EntityRecord.model_validate_json(row["payload"])
                aliases = sorted(set(existing.aliases + entity.aliases + [entity.canonical_name]))
                updated = existing.model_copy(update={"aliases": aliases})
                self._connection.execute("UPDATE entities SET payload=? WHERE entity_id=?",
                                          (self._dump(updated), existing.entity_id))
                self._connection.commit()
                return updated, False
            self._connection.execute(
                "INSERT INTO entities(entity_id,tenant_id,normalized_name,payload) VALUES(?,?,?,?)",
                (entity.entity_id, entity.tenant_id, normalized, self._dump(entity)),
            )
            self._connection.commit()
        return entity, True

    def add_evidence(self, evidence: EvidenceRecord) -> EvidenceRecord:
        with self._lock:
            source = self.get_source(evidence.source_id, tenant_id=evidence.tenant_id)
            if not source:
                raise StoreError("Evidence source does not exist in the same tenant")
            if not evidence.access_labels.issubset(source.access_labels):
                raise StoreError("Evidence access labels cannot be broader than its source")
            if evidence.event_id:
                row = self._connection.execute(
                    "SELECT payload FROM events WHERE event_id=? AND tenant_id=?",
                    (evidence.event_id, evidence.tenant_id),
                ).fetchone()
                if not row:
                    raise StoreError("Evidence event does not exist in the same tenant")
                event = EventRecord.model_validate_json(row["payload"])
                if event.source_id != evidence.source_id:
                    raise StoreError("Evidence event and source_id do not match")
                if not evidence.access_labels.issubset(event.access_labels):
                    raise StoreError("Evidence access labels cannot be broader than its event")
                if evidence.quote:
                    if evidence.start_char is not None and evidence.end_char is not None:
                        if evidence.end_char > len(event.content):
                            raise StoreError("Evidence span extends beyond captured event content")
                        excerpt = event.content[evidence.start_char:evidence.end_char]
                        if excerpt != evidence.quote:
                            raise StoreError("Evidence quote does not match the declared source span")
                    elif evidence.quote not in event.content:
                        raise StoreError("Evidence quote cannot be found in captured event content")
            self._connection.execute(
                "INSERT OR REPLACE INTO evidence(evidence_id,tenant_id,source_id,event_id,payload) VALUES(?,?,?,?,?)",
                (evidence.evidence_id, evidence.tenant_id, evidence.source_id, evidence.event_id, self._dump(evidence)),
            )
            self._connection.commit()
        return evidence

    def _get_evidence_raw(self, evidence_id: str, *, tenant_id: str) -> EvidenceRecord | None:
        with self._lock:
            row = self._connection.execute(
                "SELECT payload FROM evidence WHERE evidence_id=? AND tenant_id=?",
                (evidence_id, tenant_id),
            ).fetchone()
        return EvidenceRecord.model_validate_json(row["payload"]) if row else None

    def get_evidence(self, evidence_id: str, *, access: AccessContext) -> EvidenceRecord | None:
        """Return evidence only when both its own and its current source policy allow access."""
        evidence = self._get_evidence_raw(evidence_id, tenant_id=access.tenant_id)
        if evidence is None or not access.can_access(evidence.tenant_id, evidence.access_labels):
            return None
        source = self.get_source(evidence.source_id, tenant_id=access.tenant_id)
        if source is None or not access.can_access(source.tenant_id, source.access_labels):
            return None
        return evidence

    def add_assertion(self, assertion: AssertionRecord) -> AssertionRecord:
        with self._lock:
            if assertion.status == AssertionStatus.ACTIVE.value and not assertion.evidence_ids:
                raise StoreError("Active assertions require at least one evidence record")
            if assertion.evidence_ids:
                evidence_records = [self._get_evidence_raw(eid, tenant_id=assertion.tenant_id)
                                    for eid in assertion.evidence_ids]
                if any(item is None for item in evidence_records):
                    raise StoreError("Every evidence_id must exist in the same tenant")
                inherited_labels = set.intersection(*(set(item.access_labels) for item in evidence_records if item))
                if not assertion.access_labels.issubset(inherited_labels):
                    raise StoreError("Assertion access labels cannot be broader than its evidence")
            self._connection.execute(
                "INSERT INTO assertions(assertion_id,tenant_id,subject_id,predicate,object_value,object_entity_id,"
                "valid_from,valid_to,recorded_at,status,payload) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (assertion.assertion_id, assertion.tenant_id, assertion.subject_id, assertion.predicate,
                 assertion.object_value, assertion.object_entity_id,
                 assertion.valid_from.isoformat() if assertion.valid_from else None,
                 assertion.valid_to.isoformat() if assertion.valid_to else None,
                 assertion.recorded_at.isoformat(), str(assertion.status), self._dump(assertion)),
            )
            self._connection.commit()
        return assertion

    def _visible(
        self, payload: str, access: AccessContext, model_type: type[ModelT]
    ) -> ModelT | None:
        model = model_type.model_validate_json(payload)
        if not access.can_access(
            getattr(model, "tenant_id"),
            getattr(model, "access_labels"),
        ):
            return None
        # Source policy may have tightened since the event/evidence was captured.
        if isinstance(model, (EventRecord, EvidenceRecord)):
            source = self.get_source(model.source_id, tenant_id=access.tenant_id)
            if not source or not access.can_access(source.tenant_id, source.access_labels):
                return None
        return model

    def _assertion_visible(self, payload: str, access: AccessContext) -> AssertionRecord | None:
        assertion = self._visible(payload, access, AssertionRecord)
        if assertion is None:
            return None
        if assertion.evidence_ids:
            accessible = [self.get_evidence(eid, access=access) for eid in assertion.evidence_ids]
            # A derived claim may depend on the full evidence set. Fail closed if any
            # linked evidence or its current source policy is no longer accessible.
            if any(item is None for item in accessible):
                return None
        return assertion

    def add_extraction_proposal(self, proposal: ExtractionProposal) -> ExtractionProposal:
        """Store a non-authoritative proposal; it never creates an active assertion."""
        with self._lock:
            source = self.get_source(proposal.source_id, tenant_id=proposal.tenant_id)
            if source is None:
                raise StoreError("Proposal source does not exist")
            if proposal.source_revision != source.checksum:
                raise StoreError("Proposal source revision does not match the captured source")
            self._connection.execute(
                "INSERT INTO extraction_proposals "
                "(proposal_id, tenant_id, source_id, source_revision, status, payload) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    proposal.proposal_id,
                    proposal.tenant_id,
                    proposal.source_id,
                    proposal.source_revision,
                    proposal.status.value if isinstance(proposal.status, ProposalStatus) else proposal.status,
                    self._dump(proposal),
                ),
            )
            self._connection.commit()
        return proposal

    def review_extraction_proposal(
        self,
        proposal_id: str,
        *,
        access: AccessContext,
        status: ProposalStatus,
        reviewer_id: str,
        review_note: str | None = None,
    ) -> ExtractionProposal | None:
        if status == ProposalStatus.PROPOSED:
            raise StoreError("Review status must approve, reject, or supersede a proposal")
        with self._lock:
            row = self._connection.execute(
                "SELECT payload FROM extraction_proposals "
                "WHERE proposal_id=? AND tenant_id=?",
                (proposal_id, access.tenant_id),
            ).fetchone()
            if row is None:
                return None
            proposal = ExtractionProposal.model_validate_json(row["payload"])
            if not access.can_access(proposal.tenant_id, proposal.access_labels):
                return None
            if proposal.status != ProposalStatus.PROPOSED:
                raise StoreError("Only proposed extraction proposals can be reviewed")
            proposal.status = status
            proposal.reviewer_id = reviewer_id
            proposal.review_note = review_note
            proposal.reviewed_at = datetime.now(timezone.utc)
            self._connection.execute(
                "UPDATE extraction_proposals SET status=?, payload=? "
                "WHERE proposal_id=? AND tenant_id=?",
                (status.value, self._dump(proposal), proposal_id, access.tenant_id),
            )
            self._connection.commit()
        return proposal

    def list_events(self, access: AccessContext, *, limit: int = 500) -> list[EventRecord]:
        with self._lock:
            rows = self._connection.execute(
                "SELECT payload FROM events WHERE tenant_id=? ORDER BY recorded_at DESC LIMIT ?",
                (access.tenant_id, limit),
            ).fetchall()
        return [m for row in rows if (m := self._visible(row["payload"], access, EventRecord)) is not None]

    def search_events(self, query: str, access: AccessContext, *, limit: int = 200) -> list[EventRecord]:
        # Broad candidate retrieval is tenant-scoped; ACL filtering occurs before return.
        with self._lock:
            rows = self._connection.execute(
                "SELECT payload FROM events WHERE tenant_id=? ORDER BY recorded_at DESC LIMIT ?",
                (access.tenant_id, limit),
            ).fetchall()
        terms = [t.casefold() for t in query.split() if len(t) > 1]
        matches = []
        for row in rows:
            event = self._visible(row["payload"], access, EventRecord)
            if event:
                text = event.content.casefold()
                score = sum(text.count(term) for term in terms)
                if score:
                    matches.append((score, event))
        matches.sort(key=lambda item: (-item[0], item[1].recorded_at))
        return [item[1] for item in matches[:limit]]

    def search_assertions(self, query: str, access: AccessContext, *, limit: int = 200,
                          valid_at: datetime | None = None, recorded_before: datetime | None = None,
                          include_non_active: bool = False) -> list[AssertionRecord]:
        with self._lock:
            rows = self._connection.execute(
                "SELECT payload FROM assertions WHERE tenant_id=? ORDER BY recorded_at DESC LIMIT ?",
                (access.tenant_id, limit * 5),
            ).fetchall()
        terms = [t.casefold() for t in query.split() if len(t) > 1]
        matches = []
        for row in rows:
            assertion = self._assertion_visible(row["payload"], access)
            if not assertion:
                continue
            if not include_non_active and assertion.status != AssertionStatus.ACTIVE.value:
                continue
            if valid_at:
                if assertion.valid_from and assertion.valid_from > valid_at:
                    continue
                if assertion.valid_to and assertion.valid_to < valid_at:
                    continue
            if recorded_before and assertion.recorded_at > recorded_before:
                continue
            haystack = " ".join([assertion.subject_id, assertion.predicate,
                                 assertion.object_value or "", assertion.object_entity_id or ""]).casefold()
            score = sum(haystack.count(term) for term in terms)
            if score:
                matches.append((score, assertion))
        matches.sort(key=lambda item: (-item[0], item[1].recorded_at))
        return [item[1] for item in matches[:limit]]

    def list_assertions(self, access: AccessContext, *, include_non_active: bool = False,
                        limit: int = 1000) -> list[AssertionRecord]:
        with self._lock:
            rows = self._connection.execute(
                "SELECT payload FROM assertions WHERE tenant_id=? ORDER BY recorded_at DESC LIMIT ?",
                (access.tenant_id, limit),
            ).fetchall()
        results = []
        for row in rows:
            assertion = self._assertion_visible(row["payload"], access)
            if assertion and (include_non_active or assertion.status == AssertionStatus.ACTIVE.value):
                results.append(assertion)
        return results

    def get_evidence_for_assertion(self, assertion: AssertionRecord, access: AccessContext) -> list[EvidenceRecord]:
        records = []
        for evidence_id in assertion.evidence_ids:
            evidence = self.get_evidence(evidence_id, access=access)
            if evidence and access.can_access(evidence.tenant_id, evidence.access_labels):
                records.append(evidence)
        return records

    def stats(self, *, tenant_id: str) -> dict[str, int]:
        with self._lock:
            counts = {}
            for table in ("sources", "events", "entities", "evidence", "assertions"):
                row = self._connection.execute(
                    f"SELECT COUNT(*) AS n FROM {table} WHERE tenant_id=?", (tenant_id,)
                ).fetchone()
                counts[table] = int(row["n"])
        return counts

    def close(self) -> None:
        with self._lock:
            self._connection.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
