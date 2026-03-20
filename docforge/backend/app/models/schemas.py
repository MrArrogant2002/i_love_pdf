from enum import Enum

from pydantic import BaseModel


class ConversionType(str, Enum):
    IMAGE_TO_PDF = "image_to_pdf"
    PDF_TO_DOCX = "pdf_to_docx"
    DOCX_TO_PDF = "docx_to_pdf"
    PDF_TO_IMAGES = "pdf_to_images"


class CreateJobResponse(BaseModel):
    job_id: str
    status: str


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    error: str | None = None
    output_files: list[str] | None = None


class HealthResponse(BaseModel):
    status: str
