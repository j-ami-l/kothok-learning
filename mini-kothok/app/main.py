"""mini-kothok API."""

import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated
from uuid import UUID

from arq import create_pool
from arq.connections import RedisSettings
from fastapi import Depends, FastAPI, HTTPException, Response, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, ValidationError

from app import answers, db, knowledge, security, testing

log = logging.getLogger("uvicorn.error")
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


class Question(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


@app.get("/")
async def page() -> FileResponse:
    return FileResponse(Path(__file__).with_name("static") / "index.html")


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


@app.delete("/sources/{source_id}", status_code=204)
async def delete_source(source_id: UUID, workspace_id: Workspace) -> None:
    """Gone from every release at once, cached answers included."""
    async with db.tenant_session(workspace_id) as conn:
        if await conn.fetchval("DELETE FROM source WHERE id = $1 RETURNING id", source_id) is None:
            raise HTTPException(404, "Source not found")
    async for key in app.state.queue.scan_iter(f"mini:ans:{workspace_id}:*"):
        await app.state.queue.delete(key)


@app.get("/review")
async def review(workspace_id: Workspace) -> dict[str, object]:
    return await knowledge.review(workspace_id)


@app.post("/sources/{source_id}/approve")
async def approve_source(source_id: UUID, workspace_id: Workspace) -> dict[str, int]:
    result = await knowledge.approve(workspace_id, source_id)
    # New knowledge is never trusted before it is tested
    await app.state.queue.enqueue_job("run_tests", str(workspace_id), result["version"])
    return result


@app.get("/versions")
async def list_versions(workspace_id: Workspace) -> list[dict[str, object]]:
    return await knowledge.versions(workspace_id)


@app.post("/versions/{number}/publish")
async def publish(number: int, workspace_id: Workspace) -> dict[str, int]:
    return await knowledge.make_live(workspace_id, number)


@app.get("/versions/{number}/report")
async def report(number: int, workspace_id: Workspace) -> dict[str, object]:
    return await testing.report(workspace_id, number)


@app.post("/versions/{number}/reviewer-approve")
async def reviewer_approve(number: int, workspace_id: Workspace) -> dict[str, int]:
    return await knowledge.reviewer_approve(workspace_id, number)


@app.websocket("/ws/chat")
async def chat(websocket: WebSocket) -> None:
    # Browsers do not apply CORS to WebSockets, so check the page's address here
    if websocket.headers.get("origin") != os.environ["PAGE_ORIGIN"]:
        await websocket.close(1008)
        return
    workspace_id = security.read_token(websocket.cookies.get(security.COOKIE))
    if workspace_id is None:
        await websocket.close(4401)
        return
    await websocket.accept()
    try:
        while True:
            try:
                question = Question.model_validate_json(await websocket.receive_text())
            except ValidationError:
                await websocket.send_json({"type": "error", "message": "Bad message"})
                continue
            try:
                # Read per question, so a publish applies in the middle of a chat
                release, vertical = await knowledge.live_policy(workspace_id)
                result = await answers.answer(workspace_id, question.text, app.state.queue, release, vertical)
                async for word in result.words:
                    await websocket.send_json({"type": "delta", "text": word})
                await websocket.send_json({
                    "type": "done", "outcome": result.outcome,
                    "sources": result.sources, "timings": result.timings,
                })
            except WebSocketDisconnect:
                raise
            except Exception:
                # One failed answer must not close the chat
                log.exception("answer failed")
                await websocket.send_json({"type": "error", "message": "Answer failed"})
    except WebSocketDisconnect:
        pass
