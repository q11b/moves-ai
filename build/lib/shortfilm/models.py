from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field, HttpUrl, field_validator


Resolution = Literal["480p", "720p", "1080p"]


class VideoGenerationRequest(BaseModel):
    model: str = Field(default="bytedance/seedance-2.0-fast", min_length=3)
    prompt: str = Field(min_length=20)
    duration: int = Field(default=5, ge=1, le=15)
    resolution: Resolution = "720p"
    fps: int = Field(default=24, ge=12, le=60)

    @field_validator("prompt")
    @classmethod
    def prompt_not_empty(cls, value: str) -> str:
        text = value.strip()
        if not text:
            raise ValueError("prompt cannot be empty")
        return text


class VideoJobCreated(BaseModel):
    id: str
    polling_url: HttpUrl


class VideoJobStatus(BaseModel):
    status: Literal["pending", "queued", "processing", "completed", "failed"]
    id: Optional[str] = None
    error: Optional[str] = None
    unsigned_urls: List[HttpUrl] = Field(default_factory=list)
