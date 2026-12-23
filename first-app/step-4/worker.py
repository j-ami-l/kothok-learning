import asyncio
import os

import asyncpg
from arq.connections import RedisSettings


async def read_page(ctx, text: str) -> int:
    await asyncio.sleep(3)  # plays slow work, like reading a big PDF
    facts = [line.split(":", 1) for line in text.splitlines() if ":" in line]
    async with ctx["db"].acquire() as conn, conn.transaction():
        for name, value in facts:
            await conn.execute(
                "INSERT INTO fact (name, value) VALUES ($1, $2)"
                " ON CONFLICT (name) DO UPDATE SET value = $2, changed_at = now()",
                name.strip(), value.strip(),
            )
    for name, _ in facts:
        await ctx["redis"].delete(f"fact:{name.strip()}")
    return len(facts)


async def startup(ctx) -> None:
    ctx["db"] = await asyncpg.create_pool(os.environ["DATABASE_URL"], min_size=1, max_size=5)


async def shutdown(ctx) -> None:
    await ctx["db"].close()


class WorkerSettings:
    functions = [read_page]
    on_startup = startup
    on_shutdown = shutdown
    redis_settings = RedisSettings.from_dsn(os.environ["REDIS_URL"])
