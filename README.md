# Skincare Tracker

A local skincare progress tracker that lets you upload dated skincare photos and retrieve all photos within a given date range.


## Architecture

```text
CLI
  → FastAPI
    → ImageService
      → MySQL metadata store
      → MinIO blob store
```

MySQL stores information about each image, such as:

* Image ID
* Date represented by the image
* Blob storage bucket and object key
* Original filename
* Content type
* File size
* Creation timestamp

MinIO stores the actual image bytes.

## Supported Operations

### Upload an image

Uploads an image associated with a specific date.

```bash
uv run skincare upload ~/Documents/face.jpg --date 2026-07-12
```

Example response:

```text
Image uploaded successfully.
Image ID: 264a02f1-0483-4c7c-b476-4d75c74474a0
Image date: 2026-07-12
```

### Get images within a date range

```bash
uv run skincare get \
  --start-date 2026-06-28 \
  --end-date 2026-07-12
```

The command prints each matching image’s:

* Image ID
* Image date
* Temporary MinIO URL

The URL can be opened in a browser to view the image.

## Local Setup

### 1. Install dependencies

```bash
uv sync
```

### 2. Configure environment variables

Create a `.env` file based on `.env.example`.

Do not commit `.env`.

### 3. Start MySQL and MinIO

```bash
docker compose up -d
```

Check that both services are running:

```bash
docker compose ps
```

The MinIO management console is available at:

```text
http://localhost:9001
```

Create a bucket named:

```text
skincare-images
```

### 4. Start the API

```bash
uv run uvicorn skincare_tracker.main:app --reload
```

The API will be available at:

```text
http://localhost:8000
```

Interactive API documentation is available at:

```text
http://localhost:8000/docs
```

## API

### Upload an image

```http
POST /images
```

Multipart form fields:

```text
image_date
file
```

### Get images within a date range

```http
GET /images?start_date=2026-06-28&end_date=2026-07-12
```

The response includes presigned MinIO URLs so clients can load image content directly from blob storage.

## Running Tests

```bash
PYTHONPATH=src uv run pytest
```

## Data Persistence

MySQL and MinIO use Docker named volumes.

Data survives:

```bash
docker compose down
docker compose up -d
```

To delete all local MySQL and MinIO data:

```bash
docker compose down -v
```

Use `down -v` carefully because it permanently removes the local Docker volumes.
