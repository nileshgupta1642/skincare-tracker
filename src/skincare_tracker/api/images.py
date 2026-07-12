from uuid import UUID

from fastapi import APIRouter, status


router = APIRouter(
    prefix="/images",
    tags=["images"],
)


@router.post("", status_code=status.HTTP_200_OK)
def upload_image() -> dict[str, str]:
    return {
        "status": "ok",
        "message": "Upload image endpoint",
    }


@router.get("/{image_id}", status_code=status.HTTP_200_OK)
def get_image(image_id: UUID) -> dict[str, str]:
    return {
        "status": "ok",
        "message": "Get image endpoint",
        "image_id": str(image_id),
    }