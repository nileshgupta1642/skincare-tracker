from datetime import date
from io import BytesIO
from unittest.mock import Mock
from uuid import uuid4

import pytest

from skincare_tracker.service.image_service import (
    ImageService,
    InvalidDateRangeError,
)
from skincare_tracker.storage.metadata_store import (
    SkincareEntryMetadata,
)


def test_upload_image_creates_blob_and_metadata() -> None:
    metadata_store = Mock()
    blob_store = Mock()

    blob_store.bucket = "skincare-images"

    service = ImageService(
        metadata_store=metadata_store,
        blob_store=blob_store,
    )

    image_date = date(2026, 7, 12)
    file_obj = BytesIO(b"fake image contents")

    result = service.upload_image(
        image_date=image_date,
        file_obj=file_obj,
        original_filename="face.jpg",
        content_type="image/jpeg",
        size_bytes=19,
    )

    blob_store.create.assert_called_once_with(
        object_key=(
            f"images/{image_date.isoformat()}/"
            f"{result.image_id}"
        ),
        file_obj=file_obj,
        content_type="image/jpeg",
    )

    metadata_store.create.assert_called_once()

    created_metadata = (
        metadata_store.create.call_args.args[0]
    )

    assert created_metadata.id == str(result.image_id)
    assert created_metadata.image_date == image_date
    assert created_metadata.image_bucket == "skincare-images"
    assert created_metadata.image_object_key == (
        f"images/{image_date.isoformat()}/"
        f"{result.image_id}"
    )
    assert created_metadata.original_filename == "face.jpg"
    assert created_metadata.content_type == "image/jpeg"
    assert created_metadata.size_bytes == 19

    assert result.image_date == image_date


def test_upload_image_passes_same_stream_to_blob_store() -> None:
    metadata_store = Mock()
    blob_store = Mock()

    blob_store.bucket = "skincare-images"

    service = ImageService(
        metadata_store=metadata_store,
        blob_store=blob_store,
    )

    file_obj = BytesIO(b"fake image contents")

    service.upload_image(
        image_date=date(2026, 7, 12),
        file_obj=file_obj,
        original_filename="face.jpg",
        content_type="image/jpeg",
        size_bytes=19,
    )

    passed_file_obj = (
        blob_store.create.call_args.kwargs["file_obj"]
    )

    assert passed_file_obj is file_obj


def test_get_images_returns_presigned_urls() -> None:
    metadata_store = Mock()
    blob_store = Mock()

    first_id = uuid4()
    second_id = uuid4()

    first_metadata = SkincareEntryMetadata(
        id=str(first_id),
        image_date=date(2026, 7, 1),
        image_bucket="skincare-images",
        image_object_key=f"images/2026-07-01/{first_id}",
        original_filename="first.jpg",
        content_type="image/jpeg",
        size_bytes=100,
    )

    second_metadata = SkincareEntryMetadata(
        id=str(second_id),
        image_date=date(2026, 7, 10),
        image_bucket="skincare-images",
        image_object_key=f"images/2026-07-10/{second_id}",
        original_filename="second.jpg",
        content_type="image/jpeg",
        size_bytes=200,
    )

    metadata_store.get_by_date_range.return_value = [
        first_metadata,
        second_metadata,
    ]

    blob_store.generate_presigned_url.side_effect = [
        "http://localhost:9000/first",
        "http://localhost:9000/second",
    ]

    service = ImageService(
        metadata_store=metadata_store,
        blob_store=blob_store,
    )

    start_date = date(2026, 7, 1)
    end_date = date(2026, 7, 14)

    results = service.get_images(
        start_date=start_date,
        end_date=end_date,
    )

    metadata_store.get_by_date_range.assert_called_once_with(
        start_date=start_date,
        end_date=end_date,
    )

    assert len(results) == 2

    assert results[0].image_id == first_id
    assert results[0].image_date == date(2026, 7, 1)
    assert results[0].image_url == (
        "http://localhost:9000/first"
    )

    assert results[1].image_id == second_id
    assert results[1].image_date == date(2026, 7, 10)
    assert results[1].image_url == (
        "http://localhost:9000/second"
    )


def test_get_images_returns_empty_list_when_none_exist() -> None:
    metadata_store = Mock()
    blob_store = Mock()

    metadata_store.get_by_date_range.return_value = []

    service = ImageService(
        metadata_store=metadata_store,
        blob_store=blob_store,
    )

    results = service.get_images(
        start_date=date(2026, 7, 1),
        end_date=date(2026, 7, 14),
    )

    assert results == []
    blob_store.generate_presigned_url.assert_not_called()


def test_get_images_rejects_invalid_date_range() -> None:
    metadata_store = Mock()
    blob_store = Mock()

    service = ImageService(
        metadata_store=metadata_store,
        blob_store=blob_store,
    )

    with pytest.raises(
        InvalidDateRangeError,
        match="start_date must be before or equal to end_date",
    ):
        service.get_images(
            start_date=date(2026, 7, 14),
            end_date=date(2026, 7, 1),
        )

    metadata_store.get_by_date_range.assert_not_called()
    blob_store.generate_presigned_url.assert_not_called()