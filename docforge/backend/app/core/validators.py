from __future__ import annotations

from pathlib import Path

import magic

from app.core.config import settings


def validate_file_size(size_bytes: int) -> None:
    max_size_bytes = settings.max_file_size_mb * 1024 * 1024
    if size_bytes > max_size_bytes:
        raise ValueError(f"File too large. Max allowed is {settings.max_file_size_mb} MB.")


def validate_magic_bytes(path: Path, expected_mimes: set[str]) -> None:
    actual_mime = magic.from_file(str(path), mime=True)
    if actual_mime not in expected_mimes:
        raise ValueError(f"Unsupported file type: {actual_mime}")
