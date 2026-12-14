"""Small in-memory rate limiter for the public demo deployment.

Protects the shared Groq/Tavily keys from runaway usage on a public Space.
Single-process only (the app runs one uvicorn worker); swap for Redis if the
deployment scales horizontally.
"""

import time
from collections import defaultdict, deque
from threading import Lock


class RateLimiter:
    def __init__(self, limit: int, window_seconds: int = 3600):
        self.limit = limit
        self.window = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str) -> tuple[bool, int, int]:
        """Return (allowed, remaining, retry_after_seconds)."""
        if self.limit <= 0:
            return True, -1, 0

        now = time.time()
        with self._lock:
            hits = self._hits[key]
            while hits and now - hits[0] > self.window:
                hits.popleft()

            if len(hits) >= self.limit:
                retry_after = int(self.window - (now - hits[0])) + 1
                return False, 0, max(retry_after, 1)

            hits.append(now)
            return True, self.limit - len(hits), 0

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()
