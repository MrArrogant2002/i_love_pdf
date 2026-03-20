# ADR 0001: Use Simplified MVP Runtime First

## Status
Accepted

## Context
The full architecture uses Celery workers and object storage. For early delivery and low maintenance overhead, MVP should ship with simpler runtime.

## Decision
Use FastAPI background tasks, local disk storage, and Redis-backed status (with in-memory fallback) for first release.

## Consequences
- Faster implementation and lower hosting complexity.
- Easy local development.
- Limited throughput and fault isolation compared to full async worker architecture.
