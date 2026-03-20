from __future__ import annotations

from pathlib import Path

from pdf2image import convert_from_path


def convert(input_file: Path, output_dir: Path, image_format: str = "png") -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    pages = convert_from_path(str(input_file))
    outputs: list[Path] = []
    for idx, image in enumerate(pages, start=1):
        out_path = output_dir / f"page_{idx}.{image_format}"
        image.save(out_path, format=image_format.upper())
        outputs.append(out_path)
    return outputs
