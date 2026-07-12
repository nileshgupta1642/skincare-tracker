import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    database_url: str = os.environ["DATABASE_URL"]

    minio_endpoint_url: str = os.environ["MINIO_ENDPOINT_URL"]
    minio_access_key: str = os.environ["MINIO_ACCESS_KEY"]
    minio_secret_key: str = os.environ["MINIO_SECRET_KEY"]
    minio_bucket: str = os.environ["MINIO_BUCKET"]


settings = Settings()