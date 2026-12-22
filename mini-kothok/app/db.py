"""Database pool and the tenant session (like Kothok's core/db.py)."""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from uuid import UUID

import asyncpg

_pool: asyncpg.Pool | None = None


async def open_pool() -> None:
    global _pool
    _pool = await asyncpg.create_pool(os.environ["DATABASE_URL"], min_size=1, max_size=5)


async def close_pool() -> None:
    if _pool is not None:
        await _pool.close()


@asynccontextmanager
async def plain_session() -> AsyncIterator[asyncpg.Connection]:
    """No workspace set, so RLS hides every business row."""
    assert _pool is not None
    async with _pool.acquire() as conn, conn.transaction():
        yield conn


@asynccontextmanager
async def tenant_session(workspace_id: UUID | str) -> AsyncIterator[asyncpg.Connection]:
    """One transaction that can only see one workspace."""
    async with plain_session() as conn:
        await conn.execute("SELECT set_config('app.workspace_id', $1, true)", str(workspace_id))
        yield conn
