from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional

from sqlalchemy import text

from skincare_tracker.storage.mysql import engine


@dataclass
class SkincareEntryMetadata:
    id: str
    image_date: date
    image_bucket: str
    image_object_key: str
    original_filename: Optional[str]
    content_type: Optional[str]
    size_bytes: Optional[int]
    created_at: Optional[datetime] = None


class MetadataStore:
    def create(self, metadata: SkincareEntryMetadata) -> None:
        query = text("""
            INSERT INTO skincare_entries (
                id,
                image_date,
                image_bucket,
                image_object_key,
                original_filename,
                content_type,
                size_bytes
            )
            VALUES (
                :id,
                :image_date,
                :image_bucket,
                :image_object_key,
                :original_filename,
                :content_type,
                :size_bytes
            )
        """)

        with engine.begin() as conn:
            conn.execute(query, {
                "id": metadata.id,
                "image_date": metadata.image_date,
                "image_bucket": metadata.image_bucket,
                "image_object_key": metadata.image_object_key,
                "original_filename": metadata.original_filename,
                "content_type": metadata.content_type,
                "size_bytes": metadata.size_bytes,
            })

    def get(self, entry_id: str) -> Optional[SkincareEntryMetadata]:
        query = text("""
            SELECT
                id,
                image_date,
                image_bucket,
                image_object_key,
                original_filename,
                content_type,
                size_bytes,
                created_at
            FROM skincare_entries
            WHERE id = :id
        """)

        with engine.connect() as conn:
            row = conn.execute(query, {"id": entry_id}).mappings().first()

        if row is None:
            return None

        return SkincareEntryMetadata(
            id=row["id"],
            image_date=row["image_date"],
            image_bucket=row["image_bucket"],
            image_object_key=row["image_object_key"],
            original_filename=row["original_filename"],
            content_type=row["content_type"],
            size_bytes=row["size_bytes"],
            created_at=row["created_at"],
        )

    def get_by_date_range(
        self,
        *,
        start_date: date,
        end_date: date,
    ) -> list[SkincareEntryMetadata]:
        query = text("""
            SELECT
                id,
                image_date,
                image_bucket,
                image_object_key,
                original_filename,
                content_type,
                size_bytes,
                created_at
            FROM skincare_entries
            WHERE image_date BETWEEN :start_date AND :end_date
            ORDER BY image_date ASC, created_at ASC
        """)

        with engine.connect() as conn:
            rows = conn.execute(
                query,
                {"start_date": start_date, "end_date": end_date},
            ).mappings().all()

        return [
            SkincareEntryMetadata(
                id=row["id"],
                image_date=row["image_date"],
                image_bucket=row["image_bucket"],
                image_object_key=row["image_object_key"],
                original_filename=row["original_filename"],
                content_type=row["content_type"],
                size_bytes=row["size_bytes"],
                created_at=row["created_at"],
            )
            for row in rows
        ]

    def update(
        self,
        entry_id: str,
        *,
        original_filename: Optional[str] = None,
        content_type: Optional[str] = None,
        size_bytes: Optional[int] = None,
        image_bucket: Optional[str] = None,
        image_object_key: Optional[str] = None,
    ) -> bool:
        query = text("""
            UPDATE skincare_entries
            SET
                original_filename = COALESCE(:original_filename, original_filename),
                content_type = COALESCE(:content_type, content_type),
                size_bytes = COALESCE(:size_bytes, size_bytes),
                image_bucket = COALESCE(:image_bucket, image_bucket),
                image_object_key = COALESCE(:image_object_key, image_object_key)
            WHERE id = :id
        """)

        with engine.begin() as conn:
            result = conn.execute(query, {
                "id": entry_id,
                "original_filename": original_filename,
                "content_type": content_type,
                "size_bytes": size_bytes,
                "image_bucket": image_bucket,
                "image_object_key": image_object_key,
            })

        return result.rowcount > 0
