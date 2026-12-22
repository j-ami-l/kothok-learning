"""Background jobs (like Kothok's worker.py and sources/jobs.py)."""

import asyncio
import os
from typing import Any

from arq import Retry
from arq.connections import RedisSettings

from app import db, knowledge, testing, text

MAX_TRIES = 3


def _prepare(title: str, body: str) -> list[tuple[str, str]]:
    return [(c, text.vector_literal(text.embed(c))) for c in text.chunk(title, body)]


async def ingest_source(ctx: dict[str, Any], workspace_id: str, source_id: str) -> int:
    async with db.tenant_session(workspace_id) as conn:
        source = await conn.fetchrow(
            "UPDATE source SET status = 'processing' WHERE id = $1 RETURNING title, body", source_id
        )
    if source is None:
        return 0
    try:
        # CPU work goes to a thread, so the event loop stays free
        rows = await asyncio.to_thread(_prepare, source["title"], source["body"])
        async with db.tenant_session(workspace_id) as conn:
            # Delete first: running the job twice gives the same result.
            # Only pending rows: approved ones belong to a release.
            for table in ("chunk", "fact"):
                await conn.execute(
                    f"DELETE FROM {table} WHERE source_id = $1 AND review_status = 'pending'", source_id
                )
            await conn.executemany(
                "INSERT INTO chunk (workspace_id, source_id, content, embedding)"
                " VALUES ($1, $2, $3, $4::text::vector)",
                [(workspace_id, source_id, content, vector) for content, vector in rows],
            )
            await conn.executemany(
                "INSERT INTO fact (workspace_id, source_id, name, value, snippet) VALUES ($1, $2, $3, $4, $5)",
                [(workspace_id, source_id, *fact) for fact in knowledge.extract(source["body"])],
            )
            await conn.execute("UPDATE source SET status = 'done' WHERE id = $1", source_id)
        return len(rows)
    except Exception as exc:
        if ctx["job_try"] < MAX_TRIES:
            raise Retry(defer=2 ** ctx["job_try"]) from exc
        async with db.tenant_session(workspace_id) as conn:
            await conn.execute("UPDATE source SET status = 'failed' WHERE id = $1", source_id)
        raise


async def run_tests(ctx: dict[str, Any], workspace_id: str, number: int) -> dict[str, object]:
    return await testing.run(workspace_id, number, ctx["redis"])


async def startup(_: dict[str, Any]) -> None:
    await db.open_pool()


async def shutdown(_: dict[str, Any]) -> None:
    await db.close_pool()


class WorkerSettings:
    functions = [ingest_source, run_tests]
    on_startup = startup
    on_shutdown = shutdown
    max_tries = MAX_TRIES
    health_check_interval = 10
    redis_settings = RedisSettings.from_dsn(os.environ.get("REDIS_URL", "redis://redis:6379/0"))
