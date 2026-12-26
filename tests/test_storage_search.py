from datetime import datetime, timedelta, timezone

import pytest

from orgweft import AccessContext, AssertionRecord, IngestionPipeline, SQLiteStore


def test_event_search_finds_old_match_outside_recent_candidate_window(store):
    if not store._fts5_available:
        pytest.skip("SQLite was built without FTS5")
    pipeline = IngestionPipeline(store)
    target = pipeline.ingest_text(
        "The legacy needle record remains relevant.",
        source_uri="file:///legacy-needle.txt",
        tenant_id="search",
    )
    for index in range(12):
        pipeline.ingest_text(
            f"Unrelated update {index}.",
            source_uri=f"file:///unrelated-{index}.txt",
            tenant_id="search",
        )

    results = store.search_events(
        "legacy needle",
        AccessContext(tenant_id="search"),
        limit=1,
    )

    assert [event.event_id for event in results] == [target.event.event_id]


def test_assertion_search_finds_old_match_outside_recent_candidate_window(store):
    if not store._fts5_available:
        pytest.skip("SQLite was built without FTS5")
    target_time = datetime(2020, 1, 1, tzinfo=timezone.utc)
    store.add_assertion(
        AssertionRecord(
            tenant_id="search",
            subject_id="project:legacy-needle",
            predicate="status",
            object_value="active",
            status="proposed",
            recorded_at=target_time,
        )
    )
    for index in range(12):
        store.add_assertion(
            AssertionRecord(
                tenant_id="search",
                subject_id=f"project:unrelated-{index}",
                predicate="status",
                object_value="active",
                status="proposed",
                recorded_at=target_time + timedelta(days=index + 1),
            )
        )

    results = store.search_assertions(
        "legacy needle",
        AccessContext(tenant_id="search"),
        limit=1,
        include_non_active=True,
    )

    assert [assertion.subject_id for assertion in results] == ["project:legacy-needle"]


def test_event_search_fallback_scans_all_tenant_records(store):
    pipeline = IngestionPipeline(store)
    target = pipeline.ingest_text(
        "The oldest fallback needle is still searchable.",
        source_uri="file:///fallback-needle.txt",
        tenant_id="search",
    )
    for index in range(12):
        pipeline.ingest_text(
            f"Unrelated fallback note {index}.",
            source_uri=f"file:///fallback-{index}.txt",
            tenant_id="search",
        )
    store._fts5_available = False

    results = store.search_events(
        "fallback needle",
        AccessContext(tenant_id="search"),
        limit=1,
    )

    assert [event.event_id for event in results] == [target.event.event_id]


def test_assertion_search_fallback_scans_all_tenant_records(store):
    target_time = datetime(2020, 1, 1, tzinfo=timezone.utc)
    target = AssertionRecord(
        tenant_id="search",
        subject_id="project:fallback-needle",
        predicate="status",
        object_value="active",
        status="proposed",
        recorded_at=target_time,
    )
    store.add_assertion(target)
    for index in range(12):
        store.add_assertion(
            AssertionRecord(
                tenant_id="search",
                subject_id=f"project:fallback-noise-{index}",
                predicate="status",
                object_value="active",
                status="proposed",
                recorded_at=target_time + timedelta(days=index + 1),
            )
        )
    store._fts5_available = False

    results = store.search_assertions(
        "fallback needle",
        AccessContext(tenant_id="search"),
        limit=1,
        include_non_active=True,
    )

    assert [assertion.assertion_id for assertion in results] == [target.assertion_id]


def test_fts_search_terms_cannot_inject_operators(store):
    pipeline = IngestionPipeline(store)
    match = pipeline.ingest_text(
        "A record with the literal foo term.",
        source_uri="file:///literal-foo.txt",
        tenant_id="search",
    )
    pipeline.ingest_text(
        "An unrelated entry.",
        source_uri="file:///unrelated-entry.txt",
        tenant_id="search",
    )

    results = store.search_events(
        'foo" OR *',
        AccessContext(tenant_id="search"),
        limit=10,
    )

    assert [event.event_id for event in results] == [match.event.event_id]


def test_search_index_backfills_existing_events_and_assertions(tmp_path):
    path = tmp_path / "existing.sqlite3"
    store = SQLiteStore(path)
    if not store._fts5_available:
        store.close()
        pytest.skip("SQLite was built without FTS5")

    target = IngestionPipeline(store).ingest_text(
        "A persisted backfill needle.",
        source_uri="file:///backfill-needle.txt",
        tenant_id="search",
    )
    assertion = AssertionRecord(
        tenant_id="search",
        subject_id="project:backfill-needle",
        predicate="status",
        object_value="active",
        status="proposed",
    )
    store.add_assertion(assertion)

    with store._lock:
        store._connection.execute("DROP TABLE event_search")
        store._connection.execute("DROP TABLE assertion_search")
        store._connection.execute("DELETE FROM search_index_meta WHERE key='fts5-v1'")
        store._connection.commit()
    store.close()

    reopened = SQLiteStore(path)
    try:
        access = AccessContext(tenant_id="search")
        assert reopened._fts5_available
        assert [
            event.event_id
            for event in reopened.search_events("backfill needle", access)
        ] == [target.event.event_id]
        assert [
            found.assertion_id
            for found in reopened.search_assertions(
                "backfill needle", access, include_non_active=True
            )
        ] == [assertion.assertion_id]
    finally:
        reopened.close()
