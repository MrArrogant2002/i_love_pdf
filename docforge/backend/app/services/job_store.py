from __future__ import annotations

import json
import time
from dataclasses import dataclass

from redis import Redis
from redis.exceptions import RedisError

from app.core.config import settings


@dataclass
class JobRecord:
    status: str
    error: str | None = None
    output_files: list[str] | None = None


class JobStore:
    def __init__(self) -> None:
        self._memory: dict[str, tuple[dict, float]] = {}
        self._redis: Redis | None = None
        try:
            self._redis = Redis.from_url(settings.redis_url, decode_responses=True)
            self._redis.ping()
        except RedisError:
            self._redis = None

    def _key(self, job_id: str) -> str:
        return f"job:{job_id}"

    def set(self, job_id: str, record: JobRecord) -> None:
        payload = {
            "status": record.status,
            "error": record.error,
            "output_files": record.output_files,
        }

        if self._redis is not None:
            self._redis.setex(self._key(job_id), settings.job_ttl_seconds, json.dumps(payload))
            return

        expiry = time.time() + settings.job_ttl_seconds
        self._memory[job_id] = (payload, expiry)

    def get(self, job_id: str) -> JobRecord | None:
        if self._redis is not None:
            raw = self._redis.get(self._key(job_id))
            if raw is None:
                return None
            payload = json.loads(raw)
            return JobRecord(**payload)

        pair = self._memory.get(job_id)
        if pair is None:
            return None

        payload, expiry = pair
        if time.time() > expiry:
            self._memory.pop(job_id, None)
            return None
        return JobRecord(**payload)


job_store = JobStore()
