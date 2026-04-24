from __future__ import annotations

import logging

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .exceptions import ApiError
from .models import VideoGenerationRequest, VideoJobCreated, VideoJobStatus

logger = logging.getLogger(__name__)


class OpenRouterVideoClient:
    def __init__(
        self,
        api_key: str,
        base_url: str,
        timeout: int = 30,
        retry_total: int = 3,
        retry_backoff_factor: float = 1.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }
        )

        retry = Retry(
            total=retry_total,
            connect=retry_total,
            read=retry_total,
            backoff_factor=retry_backoff_factor,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST"],
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def submit_video(self, payload: VideoGenerationRequest) -> VideoJobCreated:
        url = f"{self.base_url}/videos"
        logger.info("Submitting video generation request")
        response = self.session.post(url, json=payload.model_dump(), timeout=self.timeout)
        data = self._safe_json(response)
        self._raise_for_failed_response(response, data)
        return VideoJobCreated.model_validate(data)

    def get_status(self, polling_url: str) -> VideoJobStatus:
        response = self.session.get(polling_url, timeout=self.timeout)
        data = self._safe_json(response)
        self._raise_for_failed_response(response, data)
        return VideoJobStatus.model_validate(data)

    def download_file(self, url: str) -> bytes:
        response = self.session.get(url, timeout=self.timeout)
        if response.status_code >= 400:
            raise ApiError(f"Download failed: HTTP {response.status_code}")
        return response.content

    @staticmethod
    def _safe_json(response: requests.Response) -> dict:
        try:
            return response.json()
        except ValueError as exc:
            raise ApiError("Invalid JSON response from API") from exc

    @staticmethod
    def _raise_for_failed_response(response: requests.Response, data: dict) -> None:
        if response.status_code >= 400:
            message = data.get("error") if isinstance(data, dict) else None
            raise ApiError(message or f"HTTP {response.status_code}")

