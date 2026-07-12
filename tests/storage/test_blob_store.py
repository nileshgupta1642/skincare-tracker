from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest

from skincare_tracker.config import settings
from skincare_tracker.storage.blob_store import BlobObject, BlobStore


def test_init_creates_path_style_s3_client():
    with patch("skincare_tracker.storage.blob_store.boto3.client") as client:
        store = BlobStore()

    assert client.call_args.args == ("s3",)
    assert client.call_args.kwargs["endpoint_url"] == settings.minio_endpoint_url
    assert client.call_args.kwargs["aws_access_key_id"] == settings.minio_access_key
    assert client.call_args.kwargs["aws_secret_access_key"] == settings.minio_secret_key
    config = client.call_args.kwargs["config"]
    assert config.signature_version == "s3v4"
    assert config.s3 == {"addressing_style": "path"}


def test_create_uploads_file_with_content_type():
    file_obj = BytesIO(b"image contents")

    with patch("skincare_tracker.storage.blob_store.boto3.client") as client:
        store = BlobStore()
        store.create(
            object_key="entries/123.jpg",
            file_obj=file_obj,
            content_type="image/jpeg",
        )

    client.return_value.upload_fileobj.assert_called_once_with(
        file_obj,
        store.bucket,
        "entries/123.jpg",
        ExtraArgs={"ContentType": "image/jpeg"},
    )


def test_get_reads_and_maps_object_response_and_closes_body():
    body = MagicMock()
    body.read.return_value = b"image contents"
    response = {
        "Body": body,
        "ContentType": "image/jpeg",
        "ContentLength": 14,
    }

    with patch("skincare_tracker.storage.blob_store.boto3.client") as client:
        client.return_value.get_object.return_value = response
        store = BlobStore()
        result = store.get("entries/123.jpg")

    client.return_value.get_object.assert_called_once_with(
        Bucket=store.bucket,
        Key="entries/123.jpg",
    )
    assert result == BlobObject(
        object_key="entries/123.jpg",
        content=b"image contents",
        content_type="image/jpeg",
        size_bytes=14,
    )
    body.close.assert_called_once_with()


def test_get_closes_body_when_read_fails():
    body = MagicMock()
    body.read.side_effect = OSError("read failed")

    with patch("skincare_tracker.storage.blob_store.boto3.client") as client:
        client.return_value.get_object.return_value = {"Body": body}
        store = BlobStore()

        with pytest.raises(OSError, match="read failed"):
            store.get("entries/123.jpg")

    body.close.assert_called_once_with()
