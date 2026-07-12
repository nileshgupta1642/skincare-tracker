from functools import lru_cache

from skincare_tracker.service.image_service import ImageService
from skincare_tracker.storage.blob_store import BlobStore
from skincare_tracker.storage.metadata_store import MetadataStore


@lru_cache
def get_image_service() -> ImageService:
    return ImageService(
        metadata_store=MetadataStore(),
        blob_store=BlobStore(),
    )