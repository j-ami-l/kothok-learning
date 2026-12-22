"""mini-kothok API."""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated
from uuid import UUID

from arq import create_pool
from arq.connections import RedisSettings
from fastapi import Depends, FastAPI, HTTPException, Response
from pydantic import BaseModel, Field

from app import db, security

Workspace = Annotated[UUID, Depends(security.current_workspace)]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    await db.open_pool()
    app.state.queue = await create_pool(RedisSettings.from_dsn(os.environ["REDIS_URL"]))
    yield
    await app.state.queue.aclose()
    await db.close_pool()


app = FastAPI(title="mini-kothok", lifespan=lifespan)


class Login(BaseModel):
    workspace: str


class SourceIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1, max_length=100_000)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/login")
async def login(body: Login, response: Response) -> dict[str, str]:
    async with db.plain_session() as conn:
        workspace_id = await conn.fetchval("SELECT find_workspace($1)", body.workspace)
    if workspace_id is None:
        raise HTTPException(404, "Unknown workspace")
    response.set_cookie(
        security.COOKIE, security.make_token(workspace_id), httponly=True, samesite="lax"
    )
    return {"workspace_id": str(workspace_id)}


@app.post("/sources", status_code=201)
async def add_source(body: SourceIn, workspace_id: Workspace) -> dict[str, object]:
    async with db.tenant_session(workspace_id) as conn:
        row = await conn.fetchrow(
            "INSERT INTO source (workspace_id, title, body) VALUES ($1, $2, $3)"
            " RETURNING id, title, status",
            workspace_id, body.title, body.body,
        )
    # Queue after the commit, or the worker may look before the row exists
    await app.state.queue.enqueue_job("ingest_source", str(workspace_id), str(row["id"]))
    return dict(row)


@app.get("/sources")
async def list_sources(workspace_id: Workspace) -> list[dict[str, object]]:
    async with db.tenant_session(workspace_id) as conn:
        # No WHERE on purpose: RLS does the filtering
        rows = await conn.fetch("SELECT id, title, status FROM source ORDER BY created_at DESC")
    return [dict(row) for row in rows]


@app.post("/sources/{source_id}/approve")
async def approve_source(source_id: UUID, workspace_id: Workspace) -> dict[str, int]:
    async with db.tenant_session(workspace_id) as conn:
        rows = await conn.fetch(
            "UPDATE chunk SET review_status = 'approved' WHERE source_id = $1 RETURNING id", source_id
        )
    if not rows:
        raise HTTPException(404, "No text to approve yet")
    return {"approved_chunks": len(rows)}
