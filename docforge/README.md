# DocForge MVP

DocForge is a browser-based document converter scaffold built from `plan.md`.

## Implemented in this MVP

- FastAPI backend with job lifecycle endpoints:
  - `POST /convert`
  - `GET /status/{job_id}`
  - `GET /download/{job_id}`
  - `GET /health`
- Conversion handlers for:
  - `image_to_pdf`
  - `pdf_to_docx`
  - `docx_to_pdf` (LibreOffice headless)
  - `pdf_to_images`
- File validation:
  - max file size guard
  - magic-byte MIME check
- Redis-backed job status store with in-memory fallback
- React + Vite + Tailwind frontend:
  - conversion selection cards
  - drag-and-drop upload
  - status polling
  - download button
- Docker setup with `api`, `frontend`, `redis`
- Basic GitHub Actions CI

## Project structure

```text
docforge/
├── frontend/
├── backend/
├── docker-compose.yml
└── .github/workflows/ci.yml
```

## Local run with Docker

1. Copy env files:

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

2. Start services:

```bash
docker compose up --build
```

3. Open:

- Frontend: `http://localhost:5173`
- Backend docs: `http://localhost:8000/docs`

## Local run without Docker

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

## Notes

- `pdf_to_images` currently returns the first output file for direct download endpoint simplicity.
- This implementation follows the simplified MVP path from the plan (synchronous processing behind background tasks), while keeping architecture ready for Celery/R2 migration.
