from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse


def create_run_dir(base_output: str, job_id: str) -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = Path(base_output) / f"{stamp}_{job_id}"
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_metadata(output_dir: Path, filename: str, payload: dict) -> Path:
    target = output_dir / filename
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return target


def infer_filename_from_url(url: str, fallback: str = "scene.mp4") -> str:
    parsed = urlparse(url)
    name = Path(parsed.path).name
    return name or fallback

