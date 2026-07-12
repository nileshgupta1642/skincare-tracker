from datetime import date, datetime
from unittest.mock import MagicMock, patch

from skincare_tracker.storage.metadata_store import (
    MetadataStore,
    SkincareEntryMetadata,
)


def make_connection_context(connection):
    context = MagicMock()
    context.__enter__.return_value = connection
    return context


def test_create_opens_transaction_and_inserts_all_metadata_fields():
    connection = MagicMock()
    metadata = SkincareEntryMetadata(
        id="entry-123",
        image_date=date(2026, 7, 12),
        image_bucket="skincare-images",
        image_object_key="entries/123.jpg",
        original_filename="routine.jpg",
        content_type="image/jpeg",
        size_bytes=42,
    )

    with patch(
        "skincare_tracker.storage.metadata_store.engine.begin",
        return_value=make_connection_context(connection),
    ):
        MetadataStore().create(metadata)

    query, params = connection.execute.call_args.args
    assert "INSERT INTO skincare_entries" in str(query)
    assert params == {
        "id": "entry-123",
        "image_date": date(2026, 7, 12),
        "image_bucket": "skincare-images",
        "image_object_key": "entries/123.jpg",
        "original_filename": "routine.jpg",
        "content_type": "image/jpeg",
        "size_bytes": 42,
    }


def test_get_returns_none_when_entry_does_not_exist():
    result = MagicMock()
    result.mappings.return_value.first.return_value = None
    connection = MagicMock()
    connection.execute.return_value = result

    with patch(
        "skincare_tracker.storage.metadata_store.engine.connect",
        return_value=make_connection_context(connection),
    ):
        metadata = MetadataStore().get("missing")

    assert metadata is None
    connection.execute.assert_called_once()


def test_get_maps_database_row_to_metadata():
    created_at = datetime(2026, 7, 11, 12, 30)
    row = {
        "id": "entry-123",
        "image_date": date(2026, 7, 11),
        "image_bucket": "skincare-images",
        "image_object_key": "entries/123.jpg",
        "original_filename": None,
        "content_type": "image/jpeg",
        "size_bytes": 42,
        "created_at": created_at,
    }
    result = MagicMock()
    result.mappings.return_value.first.return_value = row
    connection = MagicMock()
    connection.execute.return_value = result

    with patch(
        "skincare_tracker.storage.metadata_store.engine.connect",
        return_value=make_connection_context(connection),
    ):
        metadata = MetadataStore().get("entry-123")

    assert metadata == SkincareEntryMetadata(
        id="entry-123",
        image_date=date(2026, 7, 11),
        image_bucket="skincare-images",
        image_object_key="entries/123.jpg",
        original_filename=None,
        content_type="image/jpeg",
        size_bytes=42,
        created_at=created_at,
    )
    assert connection.execute.call_args.args[1] == {"id": "entry-123"}


def test_update_returns_whether_a_row_was_updated_and_binds_partial_values():
    connection = MagicMock()
    connection.execute.return_value.rowcount = 1

    with patch(
        "skincare_tracker.storage.metadata_store.engine.begin",
        return_value=make_connection_context(connection),
    ):
        updated = MetadataStore().update(
            "entry-123",
            content_type="image/png",
            size_bytes=99,
        )

    assert updated is True
    assert connection.execute.call_args.args[1] == {
        "id": "entry-123",
        "original_filename": None,
        "content_type": "image/png",
        "size_bytes": 99,
        "image_bucket": None,
        "image_object_key": None,
    }


def test_update_returns_false_when_no_row_matches():
    connection = MagicMock()
    connection.execute.return_value.rowcount = 0

    with patch(
        "skincare_tracker.storage.metadata_store.engine.begin",
        return_value=make_connection_context(connection),
    ):
        updated = MetadataStore().update("missing", original_filename="new.jpg")

    assert updated is False
