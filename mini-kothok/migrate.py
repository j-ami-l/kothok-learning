"""Tiny Alembic: run each new .sql file once, in order, as the admin role."""

import asyncio
import os
from pathlib import Path

import asyncpg


async def main() -> None:
    conn = await asyncpg.connect(os.environ["ADMIN_DATABASE_URL"])
    await conn.execute("CREATE TABLE IF NOT EXISTS schema_version (name text PRIMARY KEY)")
    done = {row["name"] for row in await conn.fetch("SELECT name FROM schema_version")}
    for path in sorted(Path("migrations").glob("*.sql")):
        if path.name in done:
            continue
        # One transaction: a broken file leaves nothing half done
        async with conn.transaction():
            await conn.execute(path.read_text())
            await conn.execute("INSERT INTO schema_version VALUES ($1)", path.name)
        print("applied", path.name)
    await conn.close()
    print("database is up to date")


asyncio.run(main())
