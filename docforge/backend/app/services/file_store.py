from __future__ import annotations

from pathlib import Path

from app.core.config import settings


class FileStore:
    def __init__(self) -> None:
        self.root = Path(settings.storage_root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def job_input_dir(self, job_id: str) -> Path:
        path = self.root / "jobs" / job_id / "input"
        path.mkdir(parents=True, exist_ok=True)
        return path

    def job_output_dir(self, job_id: str) -> Path:
        path = self.root / "jobs" / job_id / "output"
        path.mkdir(parents=True, exist_ok=True)
        return path

    def output_file(self, job_id: str, filename: str) -> Path:
        return self.job_output_dir(job_id) / filename


file_store = FileStore()
