from __future__ import annotations
from collections import defaultdict, deque
from dataclasses import dataclass
from threading import RLock
from time import monotonic
from typing import Any
from backend.app.core.config import settings
try:
    import redis.asyncio as redis
except Exception:
    redis = None

@dataclass
class Circuit:
    failures: int = 0
    state: str = "closed"
    opened_at: float = 0.0

class GatewayState:
    def __init__(self):
        self.lock = RLock()
        self.hits: dict[str, deque[float]] = defaultdict(deque)
        self.quota_hits: dict[str, deque[float]] = defaultdict(deque)
        self.circuits: dict[str, Circuit] = defaultdict(Circuit)
        self.counters = {"requests": 0, "rate_limited": 0, "quota_rejected": 0, "circuit_open": 0, "5xx": 0}
        self.services = {
            "erp-core": {"version": "v1", "status": "healthy", "route": "/api/v1/*", "timeout_ms": 3000},
            "realtime": {"version": "v1", "status": "healthy", "route": "/ws/events", "timeout_ms": 5000},
            "ai-provider": {"version": "v1", "status": "protected", "route": "/api/v1/ai/*", "timeout_ms": 15000},
        }

    def _trim(self, q: deque[float], window: float, now: float):
        while q and now - q[0] >= window:
            q.popleft()

    def allow_rate(self, key: str, limit: int, window: float = 60) -> tuple[bool, int]:
        now = monotonic()
        with self.lock:
            q = self.hits[key]; self._trim(q, window, now)
            if len(q) >= limit:
                self.counters["rate_limited"] += 1
                return False, 0
            q.append(now)
            return True, max(0, limit - len(q))

    def allow_quota(self, key: str, limit: int, window: float = 3600) -> tuple[bool, int]:
        now = monotonic()
        with self.lock:
            q = self.quota_hits[key]; self._trim(q, window, now)
            if len(q) >= limit:
                self.counters["quota_rejected"] += 1
                return False, 0
            q.append(now)
            return True, max(0, limit - len(q))

    def circuit_status(self, service: str) -> dict[str, Any]:
        with self.lock:
            c = self.circuits[service]
            if c.state == "open" and monotonic() - c.opened_at >= 30:
                c.state = "half-open"
            return {"state": c.state, "failures": c.failures}

    def record_failure(self, service: str):
        with self.lock:
            c = self.circuits[service]; c.failures += 1
            if c.failures >= 5:
                c.state = "open"; c.opened_at = monotonic(); self.counters["circuit_open"] += 1

    def record_success(self, service: str):
        with self.lock:
            c = self.circuits[service]; c.failures = 0; c.state = "closed"

    def snapshot(self):
        with self.lock:
            return {
                "counters": dict(self.counters),
                "services": [{"name": k, **v, "circuit": self.circuit_status(k)} for k, v in self.services.items()],
                "policies": {
                    "anonymous_per_minute": 60,
                    "authenticated_per_minute": 300,
                    "admin_per_minute": 1000,
                    "hourly_quota": 10000,
                    "circuit_failure_threshold": 5,
                    "circuit_recovery_seconds": 30,
                },
            }

gateway_state = GatewayState()

class RedisGatewayStore:
    """Distributed sliding-window state. Falls back cleanly when Redis is unavailable."""
    def __init__(self):
        self.client = redis.from_url(settings.redis_url, decode_responses=True) if redis else None

    async def allow(self, namespace: str, key: str, limit: int, window: int) -> tuple[bool, int, bool]:
        if not self.client:
            return True, limit, False
        import time, uuid
        now = time.time(); redis_key = f"ashkanerp:gateway:{namespace}:{key}"
        try:
            pipe = self.client.pipeline()
            pipe.zremrangebyscore(redis_key, 0, now - window)
            pipe.zcard(redis_key)
            count = (await pipe.execute())[1]
            if count >= limit:
                return False, 0, True
            member = f"{now}:{uuid.uuid4().hex}"
            pipe = self.client.pipeline()
            pipe.zadd(redis_key, {member: now})
            pipe.expire(redis_key, window + 5)
            await pipe.execute()
            return True, max(0, limit - count - 1), True
        except Exception:
            return True, limit, False

    async def close(self):
        if self.client:
            await self.client.aclose()

redis_store = RedisGatewayStore()

