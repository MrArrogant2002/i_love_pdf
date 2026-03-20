# DocForge — Universal Document Converter App
### Software Architecture Blueprint

---

## 1. Project Charter & Requirements

### Business Goals
- Provide a fast, reliable, browser-based document conversion tool with zero installation required.
- Target individual users, students, and small businesses who need frequent document transformations.
- Monetize via a freemium model (limited conversions/day for free, unlimited on Pro).

### Target Users
- **Students & Academics** — converting lecture PDFs to editable DOCX for note-taking.
- **Professionals** — generating PDFs from images for invoices, reports, submissions.
- **Casual Users** — quick one-off conversions without installing desktop software.

### Success Metrics
- < 5s average conversion time for files under 10 MB.
- 99.5% uptime SLA.
- < 2% error rate on conversions.
- 1000 DAU within 3 months of launch.

---

### Functional Requirements (MoSCoW)

#### Must Have
- Image(s) → PDF (JPG, PNG, WEBP, BMP, TIFF)
- PDF → DOCX
- PDF → Images (PNG/JPG per page)
- DOCX → PDF
- Multi-file upload (batch conversion)
- Download converted file immediately
- File deletion after 1 hour (privacy)

#### Should Have
- PDF → PPT
- PDF → Excel (tables)
- Image compression tool
- Merge multiple PDFs
- Split PDF by page range

#### Could Have
- OCR on scanned PDFs (extract searchable text)
- Cloud storage integration (Google Drive, Dropbox)
- Conversion history (for logged-in users)

#### Won't Have (v1)
- Real-time collaborative editing
- Mobile native app

---

### Non-Functional Requirements
| Concern | Requirement |
|---|---|
| Performance | Conversions complete in < 5s for < 10 MB |
| Security | Files encrypted in transit and at rest, auto-deleted after 1h |
| Scalability | Handle 500 concurrent conversions |
| Availability | 99.5% uptime |
| Compliance | GDPR-aware (no persistent PII storage) |
| Accessibility | WCAG 2.1 AA |

### Constraints
- **Team**: 1–2 developers (solo/indie project)
- **Budget**: Low — prefer open-source libraries, free tiers
- **Timeline**: MVP in 6–8 weeks
- **Regulations**: GDPR (EU users), file privacy obligations

### Risks & Mitigations
| Risk | Mitigation |
|---|---|
| Large file processing timeouts | Async job queue + progress polling |
| PDF→DOCX quality loss | Use LibreOffice + Pandoc fallback; set user expectations |
| Storage abuse | File size cap (25 MB), auto-deletion, rate limiting |
| Dependency on heavy tools (LibreOffice) | Containerize cleanly, cold start < 3s |

---

## 2. Technology Stack & Justification

### Frontend
| Layer | Choice | Justification |
|---|---|---|
| Framework | **React + Vite** | Fast dev experience, huge ecosystem, excellent file upload libs |
| Styling | **Tailwind CSS** | Utility-first, no runtime overhead, rapid UI build |
| State | **Zustand** | Lightweight, no boilerplate vs Redux |
| File Upload | **react-dropzone** | Drag-and-drop, MIME type validation, widely used |
| Progress | **Polling / SSE** | Simple progress feedback without WebSocket complexity |
| Hosting | **Vercel** | Free tier, edge CDN, instant deploys |

### Backend
| Layer | Choice | Justification |
|---|---|---|
| Runtime | **Python + FastAPI** | Python has the best document processing library ecosystem |
| Task Queue | **Celery + Redis** | Async conversion jobs; Redis free tier on Railway/Render |
| Auth | **JWT (optional v1)** | Stateless, simple; skip for fully anonymous MVP |
| File Storage | **Local disk (dev) → AWS S3 / Cloudflare R2 (prod)** | R2 = S3-compatible, zero egress fees |
| Hosting | **Railway or Render** | Docker-native, free/cheap tiers for small workloads |

### Conversion Libraries (Core)
| Conversion | Library |
|---|---|
| Image → PDF | **Pillow** (img2pdf for lossless) |
| PDF → DOCX | **pdf2docx** (wraps pdfminer + docx) |
| DOCX → PDF | **LibreOffice headless** (`soffice --convert-to pdf`) |
| PDF → Images | **pdf2image** (poppler wrapper) |
| OCR (optional) | **Tesseract + pytesseract** |
| PDF Merge/Split | **PyPDF2 / pypdf** |
| PDF → PPTX | **python-pptx + pdf2image** (render pages as slide images) |

### Database & Storage
| Concern | Choice |
|---|---|
| Job metadata | **Redis** (already used for Celery; store job status + TTL) |
| User accounts (optional) | **PostgreSQL** via Supabase free tier |
| File storage | **Cloudflare R2** (S3-compatible, free egress) |

> **No heavy DB needed for anonymous MVP.** Redis TTL handles file lifecycle cleanly.

---

## 3. System Architecture & Data Flow

### High-Level Components

```
┌────────────────────────────────────────────────────────────────┐
│                        USER BROWSER                            │
│   React App (Vite)  ─── Drag & Drop Upload ─── Progress View  │
└─────────────────────────────┬──────────────────────────────────┘
                              │ HTTPS (multipart/form-data)
┌─────────────────────────────▼──────────────────────────────────┐
│                      FastAPI Backend                           │
│  POST /convert  ──► Validate ──► Upload to R2 ──► Enqueue Job  │
│  GET  /status/{job_id}   ◄── Poll job status from Redis        │
│  GET  /download/{job_id} ◄── Stream output file from R2        │
└─────────────────────────────┬──────────────────────────────────┘
                              │ Celery task
┌─────────────────────────────▼──────────────────────────────────┐
│                     Celery Worker(s)                           │
│  Pull job ──► Download input from R2 ──► Run conversion        │
│           ──► Upload output to R2 ──► Update Redis status      │
└─────────────────────────────┬──────────────────────────────────┘
                              │
            ┌─────────────────┼──────────────────┐
            ▼                 ▼                  ▼
        Redis (queue      Cloudflare R2      LibreOffice /
        + job state)      (file storage)     Pillow / pdf2docx
```

### Critical User Journey — Image to PDF

```
1. User drops 3 JPG files onto the UI
2. Frontend validates (MIME type, size < 25 MB total)
3. POST /convert {files, conversion_type: "image_to_pdf"}
4. Backend:
   a. Generates job_id (UUID)
   b. Uploads files to R2 under /jobs/{job_id}/input/
   c. Enqueues Celery task with job_id
   d. Returns {job_id, status: "queued"}
5. Frontend polls GET /status/{job_id} every 1.5s
6. Worker picks up task:
   a. Downloads files from R2
   b. Runs Pillow / img2pdf conversion
   c. Uploads output PDF to R2 under /jobs/{job_id}/output/
   d. Sets Redis key: job:{job_id} = {status: "done", output_key: "..."}
   e. Sets TTL = 3600s on all R2 objects (via lifecycle rule) and Redis key
7. Frontend sees status=done, shows Download button
8. GET /download/{job_id} → Backend streams file from R2 with Content-Disposition header
9. File served; user downloads PDF
```

---

## 4. Security Architecture

### Threat Model (STRIDE)
| Threat | Vector | Mitigation |
|---|---|---|
| Spoofing | Fake job_id access | Job IDs are UUIDs; output URLs signed (S3 presigned / R2 presigned) |
| Tampering | Malicious file upload | MIME validation, magic-byte check, sandbox worker process |
| Repudiation | Abuse tracking | Rate limiting per IP, request logging |
| Information Disclosure | Other users' files | Files under UUID paths, presigned URLs (1h expiry), no directory listing |
| Denial of Service | Upload flooding | 25 MB file cap, 10 req/min rate limit (slowapi), queue depth cap |
| Elevation of Privilege | Code execution via file | Run LibreOffice in subprocess with `--norestore --headless`, non-root user in Docker |

### Authentication & Authorization
- **MVP**: Anonymous — job_id is the only secret. UUID v4 is sufficiently unguessable.
- **v2**: Optional signup with JWT. Email + password via Supabase Auth.
- Rate limiting: `slowapi` middleware on FastAPI (10 conversions/hour for anonymous).

### Data Protection
- Files in transit: TLS 1.3 (enforced by Cloudflare/Vercel).
- Files at rest: R2 server-side encryption (AES-256, default).
- Auto-delete: R2 lifecycle rule deletes files after 3600s. Redis key TTL mirrors this.
- No PII stored: anonymous mode stores zero user data.

### API Security
- Input validation: Pydantic models on all endpoints.
- File type validation: python-magic (magic bytes), not just extension.
- CORS: Whitelist frontend origin only.
- Max file size: enforced at Nginx/Caddy reverse proxy level (25 MB).

---

## 5. Scalability & Performance

### Scaling Strategy
- **Horizontal Worker Scaling**: Celery workers are stateless — add more worker containers under load. Railway/Render auto-scale on CPU.
- **Queue Depth Monitoring**: Alert if Celery queue depth > 50 jobs.
- **R2 is inherently scalable**: No bottleneck on file storage.

### Performance Optimizations
| Optimization | Approach |
|---|---|
| Fast image→PDF | Use `img2pdf` (lossless, no re-encoding) instead of Pillow for pure image inputs |
| PDF→DOCX speed | Pre-warm LibreOffice process (JVM-style warm start via `--accept` socket mode) |
| Concurrency | Celery `concurrency=4` per worker; I/O-bound tasks use `gevent` pool |
| Frontend | Lazy-load conversion panels; tree-shake unused icons |
| Caching | Cache conversion of identical files (SHA256 hash check in Redis, 15-min TTL) |

### Monitoring
- **Uptime**: UptimeRobot (free tier) — ping `/health` endpoint.
- **Logs**: Structured JSON logging (Python `structlog`), ship to Logtail free tier.
- **Metrics**: Celery Flower dashboard for queue visibility.
- **Error Tracking**: Sentry free tier (5K errors/month).

---

## 6. UI/UX Design Principles

### Personas
1. **Priya, 22, Student** — needs PDF→DOCX fast for editing lecture notes. Not tech-savvy.
2. **Rahul, 35, Freelancer** — converts invoice images to PDF daily. Needs batch support.

### Design System
- **Color Palette**: Neutral dark (#0F172A bg) + electric indigo accent (#6366F1). Clean, modern, trustworthy.
- **Typography**: Inter (system-font fallback for speed).
- **Components**: Reusable `<ConversionCard>`, `<DropZone>`, `<ProgressBar>`, `<FileChip>`.
- **Accessibility**: `aria-live` regions for conversion progress; keyboard-navigable dropzone.

### Interaction Design
- **Mobile-first**: Touch-friendly drag-and-drop (tap to browse fallback).
- **Loading States**: Spinner + percentage for long conversions; skeleton loaders on UI init.
- **Error Handling**: Inline errors with actionable messages ("File too large — max 25 MB. Try compressing first.").
- **Empty State**: Illustrated drop zone with supported format chips.

### Conversion Selection UX
- Tab-based layout: "Image → PDF | PDF → DOCX | PDF → Images | More Tools"
- Each tab reveals its own dropzone — no cognitive overload.

---

## 7. Development Practices & Clean Code

### Code Quality
- **Python**: `ruff` (linting + formatting), `mypy` (type checking), pre-commit hooks.
- **JavaScript**: ESLint + Prettier, Husky pre-commit.
- **Commit style**: Conventional Commits (`feat:`, `fix:`, `chore:`).

### Version Control
- `main` — production-ready, protected branch.
- `dev` — integration branch.
- Feature branches: `feat/pdf-to-docx`, `fix/upload-validation`.
- PRs require passing CI before merge (even for solo dev — discipline matters).

### Documentation
- `README.md`: Setup, env vars, local dev guide.
- `ARCHITECTURE.md`: This plan (abbreviated).
- API auto-docs: FastAPI `/docs` (Swagger) auto-generated.
- ADR folder: `docs/adr/` for major decisions.

### Technical Debt Management
- Weekly 30-min "debt review" session.
- Tag TODO comments with `# DEBT(priority):` and track in GitHub Issues.

---

## 8. Testing Strategy

### Test Pyramid

```
        /\
       /E2E\      5%  — Playwright: full upload→download flow
      /──────\
     /Integr. \   25% — pytest: API endpoints with real files
    /────────── \
   /   Unit      \ 70% — pytest: conversion functions, validators
  /────────────────\
```

### Test Coverage Targets
- Unit: `test_image_to_pdf.py`, `test_pdf_split.py`, `test_validators.py`
- Integration: `test_api_convert.py` — uploads real 1-page PDF, asserts DOCX output.
- E2E: Playwright script simulates full browser session.
- Regression: Keep a `/tests/fixtures/` folder with known-good input/output pairs.

### CI Integration
- GitHub Actions runs `pytest` + `ruff` on every PR.
- Playwright E2E runs nightly on `dev` branch.

---

## 9. DevOps & Deployment

### Project Structure
```
docforge/
├── frontend/          # React + Vite
│   ├── src/
│   └── Dockerfile
├── backend/           # FastAPI
│   ├── app/
│   │   ├── api/       # Route handlers
│   │   ├── workers/   # Celery tasks
│   │   ├── converters/ # Conversion logic (one file per type)
│   │   └── core/      # Config, storage, security
│   ├── Dockerfile
│   └── requirements.txt
├── docker-compose.yml # Local dev
└── .github/workflows/ # CI/CD
```

### Docker Setup
- **Backend Dockerfile**: Python 3.11-slim + LibreOffice + Poppler + Tesseract layers.
- **Worker Dockerfile**: Same image, different CMD (`celery worker`).
- **docker-compose.yml**: `api`, `worker`, `redis` services for local dev.

### CI/CD Pipeline (GitHub Actions)
```
Push → Lint & Test → Build Docker Images → Push to Registry → Deploy to Railway
```
- **Staging**: Auto-deploy `dev` branch to staging environment.
- **Production**: Manual approve + deploy `main` branch.

### Infrastructure
- **Frontend**: Vercel (free tier, CDN, auto-SSL).
- **Backend + Worker**: Railway (Dockerfile deploy, managed Redis add-on).
- **Storage**: Cloudflare R2 (zero egress cost vs AWS S3).
- **DNS**: Cloudflare (free, DDoS protection included).

---

## 10. Monitoring & Observability

| Layer | Tool | What to Watch |
|---|---|---|
| Uptime | UptimeRobot | `/health` endpoint, 1-min interval |
| Errors | Sentry (free) | Unhandled exceptions, conversion failures |
| Logs | Logtail / Betterstack | Structured JSON logs, search by job_id |
| Queue | Celery Flower | Queue depth, failed tasks, worker status |
| Business | Simple DB/Redis counters | Conversions/day by type |

### Alerting Rules
- Queue depth > 50 → PagerDuty/email alert.
- Error rate > 5% in 5 min → Sentry alert.
- `/health` down for 2 consecutive checks → UptimeRobot SMS.

### Backup & DR
- R2 versioning enabled (protects against accidental overwrites).
- Redis: persistence via RDB snapshots every 15 min (Railway managed).
- Recovery objective: RTO < 30 min, RPO < 15 min.

---

## 11. Project Timeline & Milestones

### Phase 1 — Foundation (Week 1–2)
- [ ] Project scaffold (React + FastAPI + Docker Compose)
- [ ] File upload API with validation
- [ ] R2 storage integration
- [ ] Redis + Celery setup
- [ ] Image → PDF conversion (Pillow + img2pdf)

### Phase 2 — Core Converters (Week 3–4)
- [ ] PDF → DOCX (pdf2docx)
- [ ] DOCX → PDF (LibreOffice headless)
- [ ] PDF → Images (pdf2image)
- [ ] Progress polling + download endpoint
- [ ] Frontend: dropzone, conversion selection, progress UI

### Phase 3 — Polish & Security (Week 5–6)
- [ ] Rate limiting
- [ ] File size validation (magic bytes)
- [ ] Auto-delete (R2 TTL + Redis TTL)
- [ ] Error handling UX
- [ ] Mobile responsiveness audit

### Phase 4 — Extended Tools + Launch (Week 7–8)
- [ ] PDF Merge / Split
- [ ] Batch conversion support
- [ ] SEO meta, OG tags, sitemap
- [ ] Monitoring setup (Sentry, UptimeRobot)
- [ ] Public launch (Product Hunt, Reddit r/webdev)

### Post-MVP Backlog
- OCR (Tesseract)
- Optional user accounts
- Google Drive integration
- PDF → PPT

---

## 12. Reality Check & Pragmatism

### What Could Go Wrong

| Risk | Severity | Notes |
|---|---|---|
| LibreOffice Docker image is ~500 MB | Medium | Use multi-stage build; keep it on a dedicated worker image |
| PDF→DOCX quality is imperfect | High | Set clear user expectations ("Best effort; complex layouts may shift") |
| Cold start latency on free tiers | Medium | Railway keeps containers warm on paid plan ($5/mo); acceptable |
| Celery adds operational complexity | Low | For <100 req/day MVP, consider **synchronous conversion** first, add Celery only when needed |

### Simplified MVP Alternative
> If you want to ship in 2 weeks as a solo dev:

- **Skip Celery entirely** — run conversions synchronously with a 30s timeout.
- **Skip R2** — use local `/tmp` storage with a cron job to clean files every hour.
- **Single Docker container** — FastAPI + all libraries, no worker separation.
- **Deploy on a single $6/mo Railway instance** — no orchestration needed.

Scale up to the full architecture only when you hit real throughput limits.

---

### Final Stack Summary

| Layer | Choice |
|---|---|
| Frontend | React + Vite + Tailwind CSS |
| Backend | Python + FastAPI |
| Task Queue | Celery + Redis |
| Conversion | Pillow, img2pdf, pdf2docx, pdf2image, LibreOffice |
| File Storage | Cloudflare R2 |
| Hosting (FE) | Vercel |
| Hosting (BE) | Railway |
| Monitoring | Sentry + UptimeRobot + Logtail |
| CI/CD | GitHub Actions |

---

*Blueprint authored by DocForge Software Architect — v1.0*
