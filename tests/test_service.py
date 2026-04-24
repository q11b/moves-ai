import pytest

from shortfilm.exceptions import ApiError, PollingTimeoutError
from shortfilm.models import VideoJobStatus
from shortfilm.service import VideoPipelineService


class StubClient:
    def __init__(self, statuses: list[str]) -> None:
        self._statuses = statuses
        self._idx = 0

    def get_status(self, polling_url: str) -> VideoJobStatus:
        status = self._statuses[self._idx]
        self._idx = min(self._idx + 1, len(self._statuses) - 1)
        if status == "completed":
            return VideoJobStatus(status="completed", unsigned_urls=["https://x.test/video.mp4"])
        if status == "failed":
            return VideoJobStatus(status="failed", error="boom")
        return VideoJobStatus(status="processing")


def test_poll_until_done_success(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("time.sleep", lambda _: None)
    service = VideoPipelineService(client=StubClient(["processing", "completed"]))
    result = service.poll_until_done("https://poll", interval_seconds=1, max_attempts=3)
    assert result.status == "completed"


def test_poll_until_done_failed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("time.sleep", lambda _: None)
    service = VideoPipelineService(client=StubClient(["failed"]))
    with pytest.raises(ApiError):
        service.poll_until_done("https://poll", interval_seconds=1, max_attempts=2)


def test_poll_until_done_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("time.sleep", lambda _: None)
    service = VideoPipelineService(client=StubClient(["processing", "processing", "processing"]))
    with pytest.raises(PollingTimeoutError):
        service.poll_until_done("https://poll", interval_seconds=1, max_attempts=2)

