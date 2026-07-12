from dataclasses import dataclass
from typing import BinaryIO, Optional

import boto3
from botocore.config import Config

from skincare_tracker.config import settings


@dataclass
class BlobObject:
    object_key: str
    content: bytes
    content_type: Optional[str]
    size_bytes: Optional[int]


class BlobStore:
    def __init__(self) -> None:
        self.bucket = settings.minio_bucket
        self.client = boto3.client(
            "s3",
            endpoint_url=settings.minio_endpoint_url,
            aws_access_key_id=settings.minio_access_key,
            aws_secret_access_key=settings.minio_secret_key,
            config=Config(
                signature_version="s3v4",
                s3={"addressing_style": "path"},
            ),
        )

    def create(
        self,
        *,
        object_key: str,
        file_obj: BinaryIO,
        content_type: str,
    ) -> None:
        self.client.upload_fileobj(
            file_obj,
            self.bucket,
            object_key,
            ExtraArgs={"ContentType": content_type},
        )

    def get(self, object_key: str) -> BlobObject:
        response = self.client.get_object(
            Bucket=self.bucket,
            Key=object_key,
        )

        body = response["Body"]
        try:
            content = body.read()
        finally:
            body.close()

        return BlobObject(
            object_key=object_key,
            content=content,
            content_type=response.get("ContentType"),
            size_bytes=response.get("ContentLength"),
        )

    def generate_presigned_url(
        self,
        *,
        object_key: str,
        expires_seconds: int,
    ) -> str:
        return self.client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket, "Key": object_key},
            ExpiresIn=expires_seconds,
        )
