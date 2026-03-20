from __future__ import annotations

from pathlib import Path

from pdf2docx import Converter


def convert(input_file: Path, output_file: Path) -> list[Path]:
    cv = Converter(str(input_file))
    try:
        cv.convert(str(output_file))
    finally:
        cv.close()
    return [output_file]
