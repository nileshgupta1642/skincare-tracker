from uuid import UUID

from fastapi import APIRouter, status

from skincare_tracker.service.image_service import ImageService


router = APIRouter(
    prefix="/images",
    tags=["images"],
)

image_service = ImageService()


@router.post("", status_code=status.HTTP_200_OK)
def upload_image() -> dict[str, str]:
    return image_service.upload_image()


@router.get("/{image_id}", status_code=status.HTTP_200_OK)
def get_image(image_id: UUID) -> dict[str, str]:
    return image_service.get_image(image_id)