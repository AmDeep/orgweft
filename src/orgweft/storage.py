"""SQLite reference store for source-linked, tenant-scoped knowledge records."""

from __future__ import annotations

import re
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel

from orgweft.models import (
    AccessContext, AccessLabelMatchMode, AssertionRecord, AssertionStatus,
    EntityRecord, EventRecord, EvidenceRecord, ExtractionProposal,
    ProposalStatus, SourceRecord,
)


class StoreError(RuntimeError):
    """Raised when a storage invariant is violated."""


ModelT = TypeVar("ModelT", bound=BaseModel)


class SQLiteStore:
    """A simple SQLite backend intended for local use and adapter development."""

    def __init__(
        self,
        path: str | Path = ".orgweft/orgweft.sqlite3",
        *,
        label_match_mode: AccessLabelMatchMode = AccessLabelMatchMode.ALL_OF,
    ) -> None:
        self.path = str(path)
        self.label_match_mode = AccessLabelMatchMode(label_match_mode)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(self.path, check_same_thread=False)
        self._connection.row_factory = sqlite3.Row
        self._lock = threading.RLock()
        self._fts5_available = False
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
        CREATE TABLE IF NOT EXISTS store_settings (
            setting_key TEXT PRIMARY KEY,
            setting_value TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS search_index_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        """)
        row = self._connection.execute(
            "SELECT setting_value FROM store_settings WHERE setting_key=?",
            ("access_label_match_mode",),
        ).fetchone()
        if row is None:
            self._connection.execute(
                "INSERT INTO store_settings(setting_key, setting_value) VALUES(?, ?)",
                ("access_label_match_mode", self.label_match_mode.value),
            )
        elif row["setting_value"] != self.label_match_mode.value:
            self._connection.close()
            raise StoreError(
                "SQLite store access-label mode differs from the persisted database mode"
            )
        self._connection.commit()
        self._create_search_indexes()

    def _create_search_indexes(self) -> None:
        """Create and backfill optional FTS5 indexes for event and assertion text."""
        try:
            self._connection.executescript("""
            CREATE VIRTUAL TABLE IF NOT EXISTS event_search
            USING fts5(event_id UNINDEXED, content, tokenize='unicode61');
            CREATE VIRTUAL TABLE IF NOT EXISTS assertion_search
            USING fts5(assertion_id UNINDEXED, content, tokenize='unicode61');
            """)
            row = self._connection.execute(
                "SELECT value FROM search_index_meta WHERE key='fts5-v1'"
            ).fetchone()
            if row is None or row["value"] != "1":
                self._connection.execute("DELETE FROM event_search")
                self._connection.execute("DELETE FROM assertion_search")
                for event_row in self._connection.execute(
                    "SELECT event_id, payload FROM events"
                ).fetchall():
                    event = EventRecord.model_validate_json(event_row["payload"])
                    self._connection.execute(
                        "INSERT INTO event_search(event_id, content) VALUES(?,?)",
                        (event.event_id, event.content),
                    )
                for assertion_row in self._connection.execute(
                    "SELECT assertion_id, payload FROM assertions"
                ).fetchall():
                    assertion = AssertionRecord.model_validate_json(assertion_row["payload"])
                    text = self._assertion_search_text(assertion)
                    self._connection.execute(
                        "INSERT INTO assertion_search(assertion_id, content) VALUES(?,?)",
                        (assertion.assertion_id, text),
                    )
                self._connection.execute(
                    "INSERT INTO search_index_meta(key, value) VALUES('fts5-v1', '1') "
                    "ON CONFLICT(key) DO UPDATE SET value=excluded.value"
                )
                self._connection.commit()
            self._fts5_available = True
        except sqlite3.OperationalError:
            # Some SQLite builds omit FTS5. Search falls back to a complete tenant scan
            # rather than silently losing records behind a bounded recent-row query.
            self._connection.rollback()
            self._fts5_available = False

    @staticmethod
    def _search_terms(query: str) -> list[str]:
        """Tokenize a query using terms accepted by SQLite's unicode61 tokenizer."""
        return [
            term.casefold()
            for term in re.findall(r"[^\W_]+", query, flags=re.UNICODE)
            if len(term) > 1
        ]

    @staticmethod
    def _fts_expression(terms: list[str]) -> str:
        """Build a quoted OR expression so query text cannot add FTS operators."""
        # _search_terms emits only Unicode letters and digits, so terms cannot
        # inject FTS operators or quote delimiters.
        return " OR ".join(f'"{term}"' for term in terms)

    @staticmethod
    def _assertion_search_text(assertion: AssertionRecord) -> str:
        return " ".join(
            value
            for value in (
                assertion.subject_id,
                assertion.predicate,
                assertion.object_value,
                assertion.object_entity_id,
            )
            if value
        )

    @staticmethod
    def _dump(model: BaseModel) -> str:
        return model.model_dump_json()

    def _labels_are_at_least_as_restrictive(
        self, candidate: set[str], parent: set[str]
    ) -> bool:
        if self.label_match_mode is AccessLabelMatchMode.ALL_OF:
            return parent.issubset(candidate)
        return candidate.issubset(parent)

    def _inherited_labels(self, label_sets: list[set[str]]) -> set[str]:
        if not label_sets:
            return set()
        if self.label_match_mode is AccessLabelMatchMode.ALL_OF:
            return set.union(*label_sets)
        return set.intersection(*label_sets)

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
            if not self._labels_are_at_least_as_restrictive(
                event.access_labels, source.access_labels
            ):
                raise StoreError("Event access labels cannot be broader than its source")
            if event.idempotency_key:
                row = self._connection.execute(
                    "SELECT payload FROM events WHERE tenant_id=? AND idempotency_key=?",
                    (event.tenant_id, event.idempotency_key),
                ).fetchone()
                if row:
                    return EventRecord.model_validate_json(row["payload"]), False
            try:
                self._connection.execute(
                    "INSERT INTO events(event_id,tenant_id,source_id,idempotency_key,recorded_at,payload) "
                    "VALUES(?,?,?,?,?,?)",
                    (event.event_id, event.tenant_id, event.source_id, event.idempotency_key,
                     event.recorded_at.isoformat(), self._dump(event)),
                )
                if self._fts5_available:
                    self._connection.execute(
                        "INSERT INTO event_search(event_id, content) VALUES(?,?)",
                        (event.event_id, event.content),
                    )
                self._connection.commit()
            except sqlite3.Error:
                self._connection.rollback()
                raise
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
            if not self._labels_are_at_least_as_restrictive(
                evidence.access_labels, source.access_labels
            ):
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
                if not self._labels_are_at_least_as_restrictive(
                    evidence.access_labels, event.access_labels
                ):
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
        if evidence is None or not access.can_access(
            evidence.tenant_id,
            evidence.access_labels,
            match_mode=self.label_match_mode,
        ):
            return None
        source = self.get_source(evidence.source_id, tenant_id=access.tenant_id)
        if source is None or not access.can_access(
            source.tenant_id,
            source.access_labels,
            match_mode=self.label_match_mode,
        ):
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
                inherited_labels = self._inherited_labels(
                    [set(item.access_labels) for item in evidence_records if item]
                )
                if not self._labels_are_at_least_as_restrictive(
                    assertion.access_labels, inherited_labels
                ):
                    raise StoreError("Assertion access labels cannot be broader than its evidence")
            try:
                self._connection.execute(
                    "INSERT INTO assertions(assertion_id,tenant_id,subject_id,predicate,object_value,object_entity_id,"
                    "valid_from,valid_to,recorded_at,status,payload) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                    (assertion.assertion_id, assertion.tenant_id, assertion.subject_id, assertion.predicate,
                     assertion.object_value, assertion.object_entity_id,
                     assertion.valid_from.isoformat() if assertion.valid_from else None,
                     assertion.valid_to.isoformat() if assertion.valid_to else None,
                     assertion.recorded_at.isoformat(), str(assertion.status), self._dump(assertion)),
                )
                if self._fts5_available:
                    self._connection.execute(
                        "INSERT INTO assertion_search(assertion_id, content) VALUES(?,?)",
                        (assertion.assertion_id, self._assertion_search_text(assertion)),
                    )
                self._connection.commit()
            except sqlite3.Error:
                self._connection.rollback()
                raise
        return assertion

    def _visible(
        self, payload: str, access: AccessContext, model_type: type[ModelT]
    ) -> ModelT | None:
        model = model_type.model_validate_json(payload)
        if not access.can_access(
            getattr(model, "tenant_id"),
            getattr(model, "access_labels"),
            match_mode=self.label_match_mode,
        ):
            return None
        # Source policy may have tightened since the event/evidence was captured.
        if isinstance(model, (EventRecord, EvidenceRecord)):
            source = self.get_source(model.source_id, tenant_id=access.tenant_id)
            if not source or not access.can_access(
                source.tenant_id,
                source.access_labels,
                match_mode=self.label_match_mode,
            ):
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

    def add_extraction_proposal(
        self, proposal: ExtractionProposal, *, access: AccessContext
    ) -> ExtractionProposal:
        """Store an authorized proposal without activating an assertion."""
        if not access.principal_id or proposal.tenant_id != access.tenant_id:
            raise StoreError("Proposal source is unavailable to this principal")
        if (
            proposal.status != ProposalStatus.PROPOSED
            or proposal.reviewer_id is not None
            or proposal.reviewed_at is not None
        ):
            raise StoreError("New extraction proposals must be unreviewed")
        with self._lock:
            self._connection.execute("BEGIN IMMEDIATE")
            try:
                source = self.get_source(proposal.source_id, tenant_id=proposal.tenant_id)
                if (
                    source is None
                    or not access.can_access(
                        source.tenant_id,
                        source.access_labels,
                        match_mode=self.label_match_mode,
                    )
                ):
                    raise StoreError("Proposal source is unavailable to this principal")
                if proposal.source_revision != source.checksum:
                    raise StoreError("Proposal source revision does not match the captured source")
                if not self._labels_are_at_least_as_restrictive(
                    proposal.access_labels, source.access_labels
                ):
                    raise StoreError("Proposal access labels cannot be broader than its source")
                proposal.proposed_by = access.principal_id
                self._connection.execute(
                    "INSERT INTO extraction_proposals "
                    "(proposal_id, tenant_id, source_id, source_revision, status, payload) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        proposal.proposal_id,
                        proposal.tenant_id,
                        proposal.source_id,
                        proposal.source_revision,
                        ProposalStatus.PROPOSED.value,
                        self._dump(proposal),
                    ),
                )
                self._connection.commit()
            except Exception:
                self._connection.rollback()
                raise
        return proposal

    def review_extraction_proposal(
        self,
        proposal_id: str,
        *,
        access: AccessContext,
        status: ProposalStatus,
        review_note: str | None = None,
    ) -> ExtractionProposal | None:
        status = ProposalStatus(status)
        if status == ProposalStatus.PROPOSED:
            raise StoreError("Review status must approve, reject, or supersede a proposal")
        if not access.principal_id:
            raise StoreError("A principal id is required to review a proposal")
        with self._lock:
            self._connection.execute("BEGIN IMMEDIATE")
            try:
                row = self._connection.execute(
                    "SELECT payload FROM extraction_proposals "
                    "WHERE proposal_id=? AND tenant_id=?",
                    (proposal_id, access.tenant_id),
                ).fetchone()
                if row is None:
                    self._connection.rollback()
                    return None
                proposal = ExtractionProposal.model_validate_json(row["payload"])
                if not access.can_access(
                    proposal.tenant_id,
                    proposal.access_labels,
                    match_mode=self.label_match_mode,
                ):
                    self._connection.rollback()
                    return None
                source = self.get_source(proposal.source_id, tenant_id=access.tenant_id)
                if (
                    source is None
                    or proposal.source_revision != source.checksum
                    or not access.can_access(
                        source.tenant_id,
                        source.access_labels,
                        match_mode=self.label_match_mode,
                    )
                    or not self._labels_are_at_least_as_restrictive(
                        proposal.access_labels, source.access_labels
                    )
                ):
                    raise StoreError("Proposal source is unavailable or has changed")
                if proposal.status != ProposalStatus.PROPOSED:
                    raise StoreError("Only proposed extraction proposals can be reviewed")
                proposal.status = status
                proposal.reviewer_id = access.principal_id
                proposal.review_note = review_note
                proposal.reviewed_at = datetime.now(timezone.utc)
                cursor = self._connection.execute(
                    "UPDATE extraction_proposals SET status=?, payload=? "
                    "WHERE proposal_id=? AND tenant_id=? AND status=?",
                    (
                        status.value,
                        self._dump(proposal),
                        proposal_id,
                        access.tenant_id,
                        ProposalStatus.PROPOSED.value,
                    ),
                )
                if cursor.rowcount != 1:
                    raise StoreError("Proposal was reviewed by another operation")
                self._connection.commit()
            except Exception:
                self._connection.rollback()
                raise
        return proposal

    def list_events(self, access: AccessContext, *, limit: int = 500) -> list[EventRecord]:
        with self._lock:
            rows = self._connection.execute(
                "SELECT payload FROM events WHERE tenant_id=? ORDER BY recorded_at DESC LIMIT ?",
                (access.tenant_id, limit),
            ).fetchall()
        return [m for row in rows if (m := self._visible(row["payload"], access, EventRecord)) is not None]

    def search_events(self, query: str, access: AccessContext, *, limit: int = 200) -> list[EventRecord]:
        terms = self._search_terms(query)
        if not terms or limit < 1:
            return []
        with self._lock:
            if self._fts5_available:
                rows = self._connection.execute(
                    "SELECT events.payload FROM event_search "
                    "JOIN events ON events.event_id=event_search.event_id "
                    "WHERE event_search MATCH ? AND events.tenant_id=?",
                    (self._fts_expression(terms), access.tenant_id),
                ).fetchall()
            else:
                rows = self._connection.execute(
                    "SELECT payload FROM events WHERE tenant_id=?",
                    (access.tenant_id,),
                ).fetchall()
        matches = []
        for row in rows:
            event = self._visible(row["payload"], access, EventRecord)
            if event:
                text = event.content.casefold()
                score = sum(text.count(term) for term in terms)
                # FTS5's unicode61 tokenizer also matches diacritic-folded terms;
                # retain those candidates even when Python's exact substring score is 0.
                if score or self._fts5_available:
                    matches.append((score, event))
        matches.sort(key=lambda item: (-item[0], item[1].recorded_at))
        return [item[1] for item in matches[:limit]]

    def search_assertions(self, query: str, access: AccessContext, *, limit: int = 200,
                          valid_at: datetime | None = None, recorded_before: datetime | None = None,
                          include_non_active: bool = False) -> list[AssertionRecord]:
        terms = self._search_terms(query)
        if not terms or limit < 1:
            return []
        with self._lock:
            if self._fts5_available:
                rows = self._connection.execute(
                    "SELECT assertions.payload FROM assertion_search "
                    "JOIN assertions ON assertions.assertion_id=assertion_search.assertion_id "
                    "WHERE assertion_search MATCH ? AND assertions.tenant_id=?",
                    (self._fts_expression(terms), access.tenant_id),
                ).fetchall()
            else:
                rows = self._connection.execute(
                    "SELECT payload FROM assertions WHERE tenant_id=?",
                    (access.tenant_id,),
                ).fetchall()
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
            haystack = self._assertion_search_text(assertion).casefold()
            score = sum(haystack.count(term) for term in terms)
            if score or self._fts5_available:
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
            if evidence and access.can_access(
                evidence.tenant_id,
                evidence.access_labels,
                match_mode=self.label_match_mode,
            ):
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
