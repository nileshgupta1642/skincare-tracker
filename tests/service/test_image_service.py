from uuid import uuid4

from skincare_tracker.service.image_service import ImageService


def test_upload_image_returns_placeholder_response() -> None:
    service = ImageService()

    response = service.upload_image()

    assert response == {
        "status": "ok",
        "message": "Upload image service called",
    }


def test_get_image_returns_placeholder_response() -> None:
    service = ImageService()
    image_id = uuid4()

    response = service.get_image(image_id)

    assert response == {
        "status": "ok",
        "message": "Get image service called",
        "image_id": str(image_id),
    }