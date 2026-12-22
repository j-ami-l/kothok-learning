"""Exact answer cache in Redis (like Kothok's answer_engine/cache.py)."""

import hashlib
import json
from uuid import UUID

from redis.asyncio import Redis

from app import text

TTL_SECONDS = 3600


def key(workspace_id: UUID, release: int, question: str) -> str:
    """Workspace and release are in the key: no leaks, and no old answers after a release."""
    normal = " ".join(text.clean(question).casefold().split())
    return f"mini:ans:{workspace_id}:{release}:{hashlib.sha256(normal.encode()).hexdigest()}"


async def get(redis: Redis, cache_key: str) -> dict[str, object] | None:
    raw = await redis.get(cache_key)
    return json.loads(raw) if raw else None


async def put(redis: Redis, cache_key: str, reply: str, sources: list[str]) -> None:
    await redis.set(cache_key, json.dumps({"reply": reply, "sources": sources}), ex=TTL_SECONDS)
