from uuid import uuid4

from fastapi.testclient import TestClient

from skincare_tracker.main import app


client = TestClient(app)


def test_upload_image_returns_200() -> None:
    response = client.post("/images")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "message": "Upload image service called",
    }


def test_get_image_returns_200() -> None:
    image_id = uuid4()

    response = client.get(f"/images/{image_id}")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "message": "Get image service called",
        "image_id": str(image_id),
    }


def test_get_image_rejects_invalid_uuid() -> None:
    response = client.get("/images/not-a-valid-uuid")

    assert response.status_code == 422