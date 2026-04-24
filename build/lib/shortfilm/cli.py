from __future__ import annotations

import json
import logging
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from .client import OpenRouterVideoClient
from .config import Settings
from .exceptions import ApiError, PollingTimeoutError, ShortfilmError
from .logger import configure_logging
from .models import VideoGenerationRequest
from .service import VideoPipelineService
from .storage import create_run_dir, infer_filename_from_url, save_metadata

app = typer.Typer(help="Professional short-film scene generator via OpenRouter")
console = Console()
logger = logging.getLogger(__name__)


def _build_service(settings: Settings) -> VideoPipelineService:
    client = OpenRouterVideoClient(
        api_key=settings.openrouter_api_key,
        base_url=settings.openrouter_base_url,
        timeout=settings.request_timeout_seconds,
        retry_total=settings.retry_total,
        retry_backoff_factor=settings.retry_backoff_factor,
    )
    return VideoPipelineService(client)


@app.command()
def generate(
    prompt: str = typer.Option(..., help="Scene prompt"),
    duration: int = typer.Option(5, min=1, max=15),
    resolution: str = typer.Option("720p"),
    fps: int = typer.Option(24, min=12, max=60),
    model: str = typer.Option("bytedance/seedance-2.0-fast"),
    out_dir: str = typer.Option("outputs"),
    poll_interval: int = typer.Option(5, min=1),
    max_attempts: int = typer.Option(60, min=1),
    log_level: str = typer.Option("INFO"),
    log_json: bool = typer.Option(False),
) -> None:
    """Submit + poll + download in one command."""
    try:
        settings = Settings(log_level=log_level, log_json=log_json, output_dir=out_dir)
        configure_logging(settings.log_level, settings.log_json)

        request = VideoGenerationRequest(
            model=model,
            prompt=prompt,
            duration=duration,
            resolution=resolution,
            fps=fps,
        )
        service = _build_service(settings)

        created = service.submit(request)
        run_dir = create_run_dir(settings.output_dir, created.id)
        save_metadata(run_dir, "request.json", request.model_dump())
        save_metadata(run_dir, "job_created.json", created.model_dump(mode="json"))

        status = service.poll_until_done(
            polling_url=str(created.polling_url),
            interval_seconds=poll_interval,
            max_attempts=max_attempts,
        )
        service.persist_status(run_dir, status)

        urls = [str(item) for item in status.unsigned_urls]
        if not urls:
            raise ApiError("No unsigned_urls returned for completed job")

        files = service.download_urls(urls, run_dir)

        table = Table(title="Generation Completed")
        table.add_column("Job ID")
        table.add_column("Output Dir")
        table.add_row(created.id, str(run_dir))
        console.print(table)
        for file in files:
            console.print(f"- Saved: {file}")

    except (ShortfilmError, ValueError) as exc:
        logger.exception("Generation failed")
        raise typer.Exit(code=1) from exc


@app.command()
def status(
    polling_url: str = typer.Option(..., help="Polling URL returned by job creation"),
    log_level: str = typer.Option("INFO"),
    log_json: bool = typer.Option(False),
) -> None:
    """Check current job status once."""
    try:
        settings = Settings(log_level=log_level, log_json=log_json)
        configure_logging(settings.log_level, settings.log_json)
        service = _build_service(settings)
        data = service.client.get_status(polling_url)
        console.print_json(data=json.dumps(data.model_dump(mode="json"), ensure_ascii=False))
    except (ShortfilmError, ValueError) as exc:
        logger.exception("Status check failed")
        raise typer.Exit(code=1) from exc


@app.command()
def download(
    url: str = typer.Option(..., help="Direct video URL"),
    output: str = typer.Option(..., help="Output file path"),
    log_level: str = typer.Option("INFO"),
    log_json: bool = typer.Option(False),
) -> None:
    """Download one video file from URL."""
    try:
        settings = Settings(log_level=log_level, log_json=log_json)
        configure_logging(settings.log_level, settings.log_json)
        service = _build_service(settings)

        target = Path(output)
        target.parent.mkdir(parents=True, exist_ok=True)

        filename = target.name or infer_filename_from_url(url)
        final_target = target.parent / filename
        final_target.write_bytes(service.client.download_file(url))
        console.print(f"Saved: {final_target}")
    except (ShortfilmError, ValueError) as exc:
        logger.exception("Download failed")
        raise typer.Exit(code=1) from exc


if __name__ == "__main__":
    app()

