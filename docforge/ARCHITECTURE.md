# DocForge Architecture (MVP)

This repository implements the `plan.md` architecture as a practical MVP.

## Current architecture

- Frontend: React + Vite + Tailwind (`frontend/`)
- Backend: FastAPI (`backend/app`)
- Job state: Redis with in-memory fallback (`backend/app/services/job_store.py`)
- Storage: Local filesystem (`backend/storage`)
- Runtime: Docker Compose with `api`, `frontend`, and `redis`

## API flow

1. Client uploads file(s) to `POST /convert` with `conversion_type`.
2. Backend validates file size and magic bytes.
3. Backend stores files in `storage/jobs/{job_id}/input`.
4. Backend schedules background conversion task.
5. Client polls `GET /status/{job_id}`.
6. On completion, client downloads file from `GET /download/{job_id}`.

## Migration path to full blueprint

- Replace local file store with Cloudflare R2 abstraction.
- Replace background tasks with Celery worker queue.
- Add presigned download URLs and stronger anonymous auth boundaries.
- Add monitoring integrations (Sentry, Flower, UptimeRobot).
- Extend with merge/split + batch download packaging.
