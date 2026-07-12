from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from pydantic import BaseModel

from skincare_tracker.dependencies import get_image_service
from skincare_tracker.service.image_service import (
    ImageService,
    InvalidDateRangeError,
)


router = APIRouter(
    prefix="/images",
    tags=["images"],
)


class UploadImageResponse(BaseModel):
    image_id: UUID
    image_date: date


class ImageResponse(BaseModel):
    image_id: UUID
    image_date: date
    image_url: str


class GetImagesResponse(BaseModel):
    images: list[ImageResponse]


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=UploadImageResponse,
)
def upload_image(
    image_date: Annotated[date, Form()],
    file: Annotated[UploadFile, File()],
    image_service: Annotated[
        ImageService,
        Depends(get_image_service),
    ],
) -> UploadImageResponse:
    result = image_service.upload_image(
        image_date=image_date,
        file_obj=file.file,
        original_filename=file.filename,
        content_type=(
            file.content_type or "application/octet-stream"
        ),
        size_bytes=file.size,
    )

    return UploadImageResponse(
        image_id=result.image_id,
        image_date=result.image_date,
    )


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=GetImagesResponse,
)
def get_images(
    start_date: Annotated[date, Query()],
    end_date: Annotated[date, Query()],
    image_service: Annotated[
        ImageService,
        Depends(get_image_service),
    ],
) -> GetImagesResponse:
    try:
        results = image_service.get_images(
            start_date=start_date,
            end_date=end_date,
        )
    except InvalidDateRangeError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error

    return GetImagesResponse(
        images=[
            ImageResponse(
                image_id=result.image_id,
                image_date=result.image_date,
                image_url=result.image_url,
            )
            for result in results
        ]
    )