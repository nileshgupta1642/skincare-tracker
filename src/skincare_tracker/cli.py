import mimetypes
import os
from datetime import date
from pathlib import Path
from typing import Annotated

import httpx
import typer
from dotenv import load_dotenv


load_dotenv()

app = typer.Typer(
    help="Upload and view skincare progress images.",
    no_args_is_help=True,
)

API_URL = os.getenv(
    "SKINCARE_API_URL",
    "http://localhost:8000",
).rstrip("/")


def parse_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as error:
        typer.echo(
            f"Invalid date '{value}'. Expected YYYY-MM-DD.",
            err=True,
        )
        raise typer.Exit(code=1) from error


def check_response(response: httpx.Response) -> None:
    try:
        response.raise_for_status()
    except httpx.HTTPStatusError as error:
        try:
            response_body = response.json()
            detail = response_body.get("detail", response_body)
        except ValueError:
            detail = response.text

        typer.echo(
            f"Request failed ({response.status_code}): {detail}",
            err=True,
        )
        raise typer.Exit(code=1) from error


@app.command()
def upload(
    image_path: Annotated[
        Path,
        typer.Argument(help="Path to the image to upload."),
    ],
    image_date: Annotated[
        str,
        typer.Option(
            "--date",
            help="Date represented by the image, in YYYY-MM-DD format.",
        ),
    ],
) -> None:
    """Upload one skincare image."""

    if not image_path.is_file():
        typer.echo(
            f"Image file does not exist: {image_path}",
            err=True,
        )
        raise typer.Exit(code=1)

    parsed_date = parse_date(image_date)

    content_type = (
        mimetypes.guess_type(image_path.name)[0]
        or "application/octet-stream"
    )

    try:
        with image_path.open("rb") as image_file:
            response = httpx.post(
                f"{API_URL}/images",
                data={
                    "image_date": parsed_date.isoformat(),
                },
                files={
                    "file": (
                        image_path.name,
                        image_file,
                        content_type,
                    ),
                },
                timeout=60.0,
            )
    except httpx.RequestError as error:
        typer.echo(
            f"Could not connect to the API: {error}",
            err=True,
        )
        raise typer.Exit(code=1) from error

    check_response(response)

    result = response.json()

    typer.echo("Image uploaded successfully.")
    typer.echo(f"Image ID: {result['image_id']}")
    typer.echo(f"Image date: {result['image_date']}")


@app.command("get")
def get_images(
    start_date: Annotated[
        str,
        typer.Option(
            "--start-date",
            help="Beginning of the date range, in YYYY-MM-DD format.",
        ),
    ],
    end_date: Annotated[
        str,
        typer.Option(
            "--end-date",
            help="End of the date range, in YYYY-MM-DD format.",
        ),
    ],
) -> None:
    """Get skincare images within a date range."""

    parsed_start_date = parse_date(start_date)
    parsed_end_date = parse_date(end_date)

    try:
        response = httpx.get(
            f"{API_URL}/images",
            params={
                "start_date": parsed_start_date.isoformat(),
                "end_date": parsed_end_date.isoformat(),
            },
            timeout=30.0,
        )
    except httpx.RequestError as error:
        typer.echo(
            f"Could not connect to the API: {error}",
            err=True,
        )
        raise typer.Exit(code=1) from error

    check_response(response)

    images = response.json()["images"]

    if not images:
        typer.echo("No images found in that date range.")
        return

    typer.echo(f"Found {len(images)} image(s):")

    for image in images:
        typer.echo("")
        typer.echo(f"Date: {image['image_date']}")
        typer.echo(f"Image ID: {image['image_id']}")
        typer.echo(f"URL: {image['image_url']}")


if __name__ == "__main__":
    app()