# DocForge: browser-based document converter

DocForge converts documents in the browser: images to PDF, PDF to Word, Word to PDF and PDF to images. You upload a file, the backend runs the conversion as a job, and you download the result when it finishes.

The app lives in [`docforge/`](docforge/). The full architecture blueprint is in [plan.md](plan.md).

## What's implemented

- **FastAPI backend** with a job lifecycle: `POST /convert`, `GET /status/{job_id}`, `GET /download/{job_id}`, `GET /health`
- **Converters:** `image_to_pdf`, `pdf_to_docx`, `docx_to_pdf` (LibreOffice headless), `pdf_to_images`
- **Upload checks:** maximum file size and a magic-byte MIME check
- **Job store:** Redis, with an in-memory fallback
- **React + Vite + Tailwind frontend:** conversion picker, drag-and-drop upload, status polling and a download button
- **Docker Compose** setup with `api`, `frontend` and `redis` services
- **GitHub Actions** CI workflow

## Run it

```bash
cd docforge
docker compose up --build
```

See [docforge/README.md](docforge/README.md) for local setup without Docker, and [docforge/ARCHITECTURE.md](docforge/ARCHITECTURE.md) for the design.

## Tech stack

Python · FastAPI · Redis · LibreOffice · React · Vite · Tailwind CSS · Docker
