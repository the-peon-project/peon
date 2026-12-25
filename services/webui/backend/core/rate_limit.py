"""
Minimal in-memory sliding-window rate limiter.

No external dependencies. Per-process (fine for single-process webui;
uvicorn workers share it only when run with --workers 1, which is the
documented deployment for this app since state lives in an in-process
ConnectionManager too).
"""
import threading
import time
from collections import deque
from typing import Deque, Dict, Tuple

from fastapi import HTTPException, Request


class SlidingWindowLimiter:
    """Thread-safe sliding window counter keyed by an arbitrary string."""

    def __init__(self):
        self._hits: Dict[str, Deque[float]] = {}
        self._lock = threading.Lock()

    def allow(self, key: str, limit: int, window_seconds: int) -> bool:
        """Return True if the key is under its limit within the window."""
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            queue = self._hits.setdefault(key, deque())
            while queue and queue[0] <= cutoff:
                queue.popleft()
            if len(queue) >= limit:
                return False
            queue.append(now)
            return True

    def reset(self, key: str) -> None:
        with self._lock:
            self._hits.pop(key, None)


# Shared limiter instances
login_limiter = SlidingWindowLimiter()
chat_message_limiter = SlidingWindowLimiter()
notification_limiter = SlidingWindowLimiter()


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def rate_limit_login(request: Request, limit_window: Tuple[int, int]) -> None:
    """FastAPI dependency: 429 when the caller IP exceeds the login budget."""
    limit, window = limit_window
    ip = _client_ip(request)
    if not login_limiter.allow(f"login:{ip}", limit, window):
        raise HTTPException(status_code=429, detail="Too many login attempts, slow down")


def chat_rate_limited(user_id: str, limit_window: Tuple[int, int]) -> bool:
    """Return True if this user's next chat message should be dropped."""
    limit, window = limit_window
    return not chat_message_limiter.allow(f"chat:{user_id}", limit, window)


def rate_limit_notification(request: Request, current_user: dict, limit_window: Tuple[int, int]) -> None:
    """FastAPI-style check: 429 when the admin user exceeds the
    notification send budget (external push channel; keep it tight)."""
    limit, window = limit_window
    if not notification_limiter.allow(f"notify:{current_user['id']}", limit, window):
        raise HTTPException(status_code=429, detail="Too many notification sends, slow down")
