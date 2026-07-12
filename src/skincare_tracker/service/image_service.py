from uuid import UUID


class ImageService:
    def upload_image(self) -> dict[str, str]:
        return {
            "status": "ok",
            "message": "Upload image service called",
        }

    def get_image(self, image_id: UUID) -> dict[str, str]:
        return {
            "status": "ok",
            "message": "Get image service called",
            "image_id": str(image_id),
        }