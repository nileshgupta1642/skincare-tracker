from dataclasses import dataclass
from datetime import date
from typing import BinaryIO
from uuid import UUID, uuid4

from skincare_tracker.storage.blob_store import BlobStore
from skincare_tracker.storage.metadata_store import (
    MetadataStore,
    SkincareEntryMetadata,
)


class InvalidDateRangeError(ValueError):
    pass


@dataclass(frozen=True)
class UploadImageResult:
    image_id: UUID
    image_date: date


@dataclass(frozen=True)
class ImageListItem:
    image_id: UUID
    image_date: date
    image_url: str


class ImageService:
    def __init__(
        self,
        metadata_store: MetadataStore,
        blob_store: BlobStore,
        presigned_url_expiration_seconds: int = 3600,
    ) -> None:
        self.metadata_store = metadata_store
        self.blob_store = blob_store
        self.presigned_url_expiration_seconds = (
            presigned_url_expiration_seconds
        )

    def upload_image(
        self,
        *,
        image_date: date,
        file_obj: BinaryIO,
        original_filename: str | None,
        content_type: str,
        size_bytes: int | None,
    ) -> UploadImageResult:
        image_id = uuid4()

        object_key = (
            f"images/{image_date.isoformat()}/{image_id}"
        )

        # Pass the original upload stream directly to MinIO.
        self.blob_store.create(
            object_key=object_key,
            file_obj=file_obj,
            content_type=content_type,
        )

        metadata = SkincareEntryMetadata(
            id=str(image_id),
            image_date=image_date,
            image_bucket=self.blob_store.bucket,
            image_object_key=object_key,
            original_filename=original_filename,
            content_type=content_type,
            size_bytes=size_bytes,
        )

        self.metadata_store.create(metadata)

        return UploadImageResult(
            image_id=image_id,
            image_date=image_date,
        )

    def get_images(
        self,
        *,
        start_date: date,
        end_date: date,
    ) -> list[ImageListItem]:
        if start_date > end_date:
            raise InvalidDateRangeError(
                "start_date must be before or equal to end_date."
            )

        metadata_entries = (
            self.metadata_store.get_by_date_range(
                start_date=start_date,
                end_date=end_date,
            )
        )

        images: list[ImageListItem] = []

        for metadata in metadata_entries:
            image_url = self.blob_store.generate_presigned_url(
                object_key=metadata.image_object_key,
                expires_seconds=self.presigned_url_expiration_seconds,
            )

            images.append(
                ImageListItem(
                    image_id=UUID(metadata.id),
                    image_date=metadata.image_date,
                    image_url=image_url,
                )
            )

        return images