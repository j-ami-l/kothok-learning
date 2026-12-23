import os
from contextlib import asynccontextmanager

import asyncpg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db = await asyncpg.create_pool(os.environ["DATABASE_URL"], min_size=1, max_size=5)
    yield
    await app.state.db.close()


app = FastAPI(lifespan=lifespan)


class FactIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    value: str = Field(min_length=1, max_length=200)


@app.post("/facts", status_code=201)
async def save_fact(fact: FactIn) -> FactIn:
    await app.state.db.execute(
        "INSERT INTO fact (name, value) VALUES ($1, $2)"
        " ON CONFLICT (name) DO UPDATE SET value = $2, changed_at = now()",
        fact.name, fact.value,
    )
    return fact


@app.get("/facts/{name}")
async def read_fact(name: str) -> dict[str, str]:
    value = await app.state.db.fetchval("SELECT value FROM fact WHERE name = $1", name)
    if value is None:
        raise HTTPException(404, "I do not know that")
    return {"name": name, "value": value}
