import pytest
from pydantic import ValidationError

from shortfilm.models import VideoGenerationRequest


def test_video_request_valid() -> None:
    req = VideoGenerationRequest(
        prompt="Ground-level cinematic handheld shot in New York City at night with chaos",
        duration=5,
        resolution="720p",
        fps=24,
    )
    assert req.duration == 5


def test_video_request_invalid_prompt() -> None:
    with pytest.raises(ValidationError):
        VideoGenerationRequest(prompt="short")

