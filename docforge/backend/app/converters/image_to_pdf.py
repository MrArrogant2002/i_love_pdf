from __future__ import annotations

from pathlib import Path

import img2pdf


def convert(input_files: list[Path], output_file: Path) -> list[Path]:
    with output_file.open("wb") as f:
        f.write(img2pdf.convert([str(path) for path in input_files]))
    return [output_file]
