"""Filesystem and campaign storage helpers."""

from __future__ import annotations

import json
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from app.config import CAMPAIGNS_DIR, ALLOWED_IMAGE_EXTENSIONS, ALLOWED_AUDIO_EXTENSIONS, MAX_UPLOAD_BYTES


def generate_campaign_id() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    short = uuid.uuid4().hex[:6]
    return f"cmp_{stamp}_{short}"


def get_campaign_dir(campaign_id: str) -> Path:
    safe_id = "".join(c for c in campaign_id if c.isalnum() or c in ("_", "-"))
    path = CAMPAIGNS_DIR / safe_id
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def load_json(path: Path) -> dict | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def validate_upload_extension(filename: str, kind: str) -> tuple[bool, str]:
    ext = Path(filename or "").suffix.lower()
    if kind == "image":
        if ext not in ALLOWED_IMAGE_EXTENSIONS:
            return False, f"Unsupported image format '{ext}'. Supported: JPG, JPEG, PNG, WEBP."
    elif kind == "audio":
        if ext not in ALLOWED_AUDIO_EXTENSIONS:
            return False, f"Unsupported audio format '{ext}'. Supported: MP3, WAV, M4A."
    return True, ext


def validate_upload_size(size_bytes: int) -> tuple[bool, str]:
    if size_bytes == 0:
        return False, "Uploaded file is empty."
    if size_bytes > MAX_UPLOAD_BYTES:
        return False, f"File exceeds maximum limit of {MAX_UPLOAD_BYTES // (1024 * 1024)} MB."
    return True, ""


def create_zip_from_files(file_paths: list[Path], zip_path: Path) -> Path:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for fp in file_paths:
            if fp.exists():
                zf.write(fp, arcname=fp.name)
    return zip_path
