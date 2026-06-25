"""File validation and local upload storage."""

from pathlib import Path
from uuid import uuid4


SUPPORTED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/gif": ".gif",
    "image/webp": ".webp",
}
MAX_IMAGE_BYTES = 7 * 1024 * 1024


def validate_image(content: bytes, media_type: str | None) -> str:
    if media_type not in SUPPORTED_IMAGE_TYPES:
        raise ValueError("Supported image types are JPEG, PNG, GIF, and WebP.")
    if not content:
        raise ValueError("Uploaded image is empty.")
    if len(content) > MAX_IMAGE_BYTES:
        raise ValueError("Image must be 7 MB or smaller.")
    return media_type


def save_upload(
    content: bytes,
    *,
    media_type: str,
    upload_dir: Path,
) -> Path:
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / f"{uuid4().hex}{SUPPORTED_IMAGE_TYPES[media_type]}"
    file_path.write_bytes(content)
    return file_path
