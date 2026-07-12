from datetime import date
from unittest.mock import ANY, Mock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from skincare_tracker.dependencies import get_image_service
from skincare_tracker.main import app
from skincare_tracker.service.image_service import (
    ImageListItem,
    ImageService,
    InvalidDateRangeError,
    UploadImageResult,
)


client = TestClient(app)


@pytest.fixture
def mock_image_service():
    service = Mock(spec=ImageService)

    app.dependency_overrides[get_image_service] = (
        lambda: service
    )

    yield service

    app.dependency_overrides.clear()


def test_upload_image_returns_201(
    mock_image_service: Mock,
) -> None:
    image_id = uuid4()
    image_date = date(2026, 7, 12)

    mock_image_service.upload_image.return_value = (
        UploadImageResult(
            image_id=image_id,
            image_date=image_date,
        )
    )

    response = client.post(
        "/images",
        data={
            "image_date": image_date.isoformat(),
        },
        files={
            "file": (
                "face.jpg",
                b"fake image contents",
                "image/jpeg",
            )
        },
    )

    assert response.status_code == 201
    assert response.json() == {
        "image_id": str(image_id),
        "image_date": "2026-07-12",
    }

    mock_image_service.upload_image.assert_called_once_with(
        image_date=image_date,
        file_obj=ANY,
        original_filename="face.jpg",
        content_type="image/jpeg",
        size_bytes=19,
    )


def test_upload_image_requires_file(
    mock_image_service: Mock,
) -> None:
    response = client.post(
        "/images",
        data={
            "image_date": "2026-07-12",
        },
    )

    assert response.status_code == 422
    mock_image_service.upload_image.assert_not_called()


def test_get_images_returns_200(
    mock_image_service: Mock,
) -> None:
    first_id = uuid4()
    second_id = uuid4()

    mock_image_service.get_images.return_value = [
        ImageListItem(
            image_id=first_id,
            image_date=date(2026, 7, 1),
            image_url="http://localhost:9000/first",
        ),
        ImageListItem(
            image_id=second_id,
            image_date=date(2026, 7, 10),
            image_url="http://localhost:9000/second",
        ),
    ]

    response = client.get(
        "/images",
        params={
            "start_date": "2026-07-01",
            "end_date": "2026-07-14",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "images": [
            {
                "image_id": str(first_id),
                "image_date": "2026-07-01",
                "image_url": (
                    "http://localhost:9000/first"
                ),
            },
            {
                "image_id": str(second_id),
                "image_date": "2026-07-10",
                "image_url": (
                    "http://localhost:9000/second"
                ),
            },
        ]
    }

    mock_image_service.get_images.assert_called_once_with(
        start_date=date(2026, 7, 1),
        end_date=date(2026, 7, 14),
    )


def test_get_images_returns_empty_list(
    mock_image_service: Mock,
) -> None:
    mock_image_service.get_images.return_value = []

    response = client.get(
        "/images",
        params={
            "start_date": "2026-07-01",
            "end_date": "2026-07-14",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "images": [],
    }


def test_get_images_returns_400_for_invalid_range(
    mock_image_service: Mock,
) -> None:
    mock_image_service.get_images.side_effect = (
        InvalidDateRangeError(
            "start_date must be before or equal to end_date."
        )
    )

    response = client.get(
        "/images",
        params={
            "start_date": "2026-07-14",
            "end_date": "2026-07-01",
        },
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": (
            "start_date must be before or equal to end_date."
        )
    }


def test_get_images_rejects_invalid_date_format(
    mock_image_service: Mock,
) -> None:
    response = client.get(
        "/images",
        params={
            "start_date": "not-a-date",
            "end_date": "2026-07-14",
        },
    )

    assert response.status_code == 422
    mock_image_service.get_images.assert_not_called()