import os
from contextlib import asynccontextmanager

import asyncpg
from arq import create_pool
from arq.connections import RedisSettings
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from redis.asyncio import Redis

KEEP_SECONDS = 60


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db = await asyncpg.create_pool(os.environ["DATABASE_URL"], min_size=1, max_size=5)
    app.state.redis = Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
    app.state.jobs = await create_pool(RedisSettings.from_dsn(os.environ["REDIS_URL"]))
    yield
    await app.state.jobs.aclose()
    await app.state.redis.aclose()
    await app.state.db.close()


app = FastAPI(lifespan=lifespan)


class FactIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    value: str = Field(min_length=1, max_length=200)


class PageIn(BaseModel):
    text: str = Field(min_length=1, max_length=100_000)


@app.post("/pages", status_code=202)
async def read_page_later(page: PageIn) -> dict[str, str]:
    job = await app.state.jobs.enqueue_job("read_page", page.text)
    return {"job": job.job_id, "status": "waiting"}


@app.post("/facts", status_code=201)
async def save_fact(fact: FactIn) -> FactIn:
    await app.state.db.execute(
        "INSERT INTO fact (name, value) VALUES ($1, $2)"
        " ON CONFLICT (name) DO UPDATE SET value = $2, changed_at = now()",
        fact.name, fact.value,
    )
    await app.state.redis.delete(f"fact:{fact.name}")  # the saved answer is old now
    return fact


@app.get("/facts/{name}")
async def read_fact(name: str) -> dict[str, str]:
    saved = await app.state.redis.get(f"fact:{name}")
    if saved is not None:
        return {"name": name, "value": saved, "from": "redis"}
    value = await app.state.db.fetchval("SELECT value FROM fact WHERE name = $1", name)
    if value is None:
        raise HTTPException(404, "I do not know that")
    await app.state.redis.set(f"fact:{name}", value, ex=KEEP_SECONDS)
    return {"name": name, "value": value, "from": "database"}
