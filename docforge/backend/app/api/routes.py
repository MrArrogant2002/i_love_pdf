from __future__ import annotations

import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.core.validators import validate_file_size, validate_magic_bytes
from app.models.schemas import ConversionType, CreateJobResponse, HealthResponse, JobStatusResponse
from app.services.conversion_service import conversion_service
from app.services.file_store import file_store
from app.services.job_store import JobRecord, job_store

router = APIRouter()

SUPPORTED_MIME_TYPES: dict[ConversionType, set[str]] = {
    ConversionType.IMAGE_TO_PDF: {
        "image/jpeg",
        "image/png",
        "image/webp",
        "image/bmp",
        "image/tiff",
    },
    ConversionType.PDF_TO_DOCX: {"application/pdf"},
    ConversionType.DOCX_TO_PDF: {
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    },
    ConversionType.PDF_TO_IMAGES: {"application/pdf"},
}


def _process_job(job_id: str, conversion_type: ConversionType, input_paths: list[Path]) -> None:
    try:
        outputs = conversion_service.run(conversion_type, input_paths, file_store.job_output_dir(job_id))
        output_files = [str(path) for path in outputs]
        job_store.set(job_id, JobRecord(status="done", output_files=output_files))
    except Exception as exc:  # noqa: BLE001
        job_store.set(job_id, JobRecord(status="failed", error=str(exc)))


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.post("/convert", response_model=CreateJobResponse)
async def create_conversion_job(
    background_tasks: BackgroundTasks,
    conversion_type: ConversionType = Form(...),
    files: list[UploadFile] = File(...),
) -> CreateJobResponse:
    if not files:
        raise HTTPException(status_code=400, detail="At least one file is required")

    job_id = str(uuid4())
    input_dir = file_store.job_input_dir(job_id)
    saved_files: list[Path] = []

    expected_mimes = SUPPORTED_MIME_TYPES[conversion_type]

    if conversion_type != ConversionType.IMAGE_TO_PDF and len(files) != 1:
        raise HTTPException(status_code=400, detail="This conversion type accepts exactly one file")

    for upload in files:
        data = await upload.read()
        validate_file_size(len(data))

        target = input_dir / upload.filename
        target.write_bytes(data)
        validate_magic_bytes(target, expected_mimes)
        saved_files.append(target)

    job_store.set(job_id, JobRecord(status="queued"))
    background_tasks.add_task(_process_job, job_id, conversion_type, saved_files)

    return CreateJobResponse(job_id=job_id, status="queued")


@router.get("/status/{job_id}", response_model=JobStatusResponse)
def job_status(job_id: str) -> JobStatusResponse:
    record = job_store.get(job_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Job not found or expired")

    return JobStatusResponse(
        job_id=job_id,
        status=record.status,
        error=record.error,
        output_files=record.output_files,
    )


@router.get("/download/{job_id}")
def download(job_id: str) -> FileResponse:
    record = job_store.get(job_id)
    if record is None or record.status != "done" or not record.output_files:
        raise HTTPException(status_code=404, detail="Output not available")

    output_path = Path(record.output_files[0])
    if not output_path.exists():
        raise HTTPException(status_code=404, detail="Output file missing")

    # For multi-file outputs (PDF -> images), users can still fetch first file quickly.
    return FileResponse(output_path, filename=output_path.name, media_type="application/octet-stream")


@router.delete("/jobs/{job_id}")
def cleanup_job(job_id: str) -> dict[str, str]:
    job_root = (Path(file_store.root) / "jobs" / job_id).resolve()
    if job_root.exists():
        shutil.rmtree(job_root)
    return {"status": "deleted"}
