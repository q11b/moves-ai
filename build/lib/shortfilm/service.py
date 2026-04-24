from __future__ import annotations

import logging
import time
from pathlib import Path

from .client import OpenRouterVideoClient
from .exceptions import ApiError, PollingTimeoutError
from .models import VideoGenerationRequest, VideoJobCreated, VideoJobStatus
from .storage import infer_filename_from_url, save_metadata

logger = logging.getLogger(__name__)


class VideoPipelineService:
    def __init__(self, client: OpenRouterVideoClient) -> None:
        self.client = client

    def submit(self, request: VideoGenerationRequest) -> VideoJobCreated:
        return self.client.submit_video(request)

    def poll_until_done(
        self,
        polling_url: str,
        interval_seconds: int,
        max_attempts: int,
    ) -> VideoJobStatus:
        for attempt in range(1, max_attempts + 1):
            status = self.client.get_status(polling_url)
            logger.info("Polling attempt=%s status=%s", attempt, status.status)

            if status.status == "completed":
                return status
            if status.status == "failed":
                raise ApiError(status.error or "Video generation failed")

            time.sleep(interval_seconds)

        raise PollingTimeoutError(
            f"Polling timed out after {max_attempts} attempts without completion"
        )

    def download_urls(self, urls: list[str], output_dir: Path) -> list[Path]:
        saved: list[Path] = []
        for index, url in enumerate(urls, start=1):
            content = self.client.download_file(url)
            name = infer_filename_from_url(url, fallback=f"scene_{index}.mp4")
            target = output_dir / name
            target.write_bytes(content)
            saved.append(target)
            logger.info("Saved file: %s", target)
        return saved

    @staticmethod
    def persist_status(output_dir: Path, status: VideoJobStatus) -> Path:
        return save_metadata(output_dir, "status.json", status.model_dump(mode="json"))

