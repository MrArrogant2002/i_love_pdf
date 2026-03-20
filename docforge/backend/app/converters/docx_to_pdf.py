from __future__ import annotations

import subprocess
from pathlib import Path


def convert(input_file: Path, output_dir: Path) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        "soffice",
        "--headless",
        "--norestore",
        "--convert-to",
        "pdf",
        "--outdir",
        str(output_dir),
        str(input_file),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"LibreOffice conversion failed: {proc.stderr.strip() or proc.stdout.strip()}")

    expected = output_dir / f"{input_file.stem}.pdf"
    if not expected.exists():
        raise RuntimeError("DOCX to PDF conversion failed: output not found")
    return [expected]
