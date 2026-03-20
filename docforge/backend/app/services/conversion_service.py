from __future__ import annotations

from pathlib import Path

from app.converters import docx_to_pdf, image_to_pdf, pdf_to_docx, pdf_to_images
from app.models.schemas import ConversionType


class ConversionService:
    def run(self, conversion_type: ConversionType, input_files: list[Path], output_dir: Path) -> list[Path]:
        if conversion_type == ConversionType.IMAGE_TO_PDF:
            return image_to_pdf.convert(input_files, output_dir / "converted.pdf")

        if conversion_type == ConversionType.PDF_TO_DOCX:
            return pdf_to_docx.convert(input_files[0], output_dir / "converted.docx")

        if conversion_type == ConversionType.DOCX_TO_PDF:
            return docx_to_pdf.convert(input_files[0], output_dir)

        if conversion_type == ConversionType.PDF_TO_IMAGES:
            return pdf_to_images.convert(input_files[0], output_dir)

        raise ValueError("Unsupported conversion type")


conversion_service = ConversionService()
