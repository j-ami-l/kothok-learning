"""mini-kothok API."""

import os
import secrets
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated
from uuid import UUID

from arq import create_pool
from arq.connections import RedisSettings
from fastapi import Depends, FastAPI, HTTPException, Response, WebSocket
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app import chat, db, knowledge, security, testing, text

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


class WidgetIn(BaseModel):
    allowed_origin: str = Field(pattern=r"^https?://[^/]+$")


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
        security.COOKIE, security.make_token(workspace_id), httponly=True, samesite="lax",
        secure=os.environ.get("SECURE_COOKIE") == "1",
    )
    return {"workspace_id": str(workspace_id)}


@app.post("/sources", status_code=201)
async def add_source(body: SourceIn, workspace_id: Workspace) -> dict[str, object]:
    async with db.tenant_session(workspace_id) as conn:
        row = await conn.fetchrow(
            "INSERT INTO source (workspace_id, title, body, content_hash) VALUES ($1, $2, $3, $4)"
            " RETURNING id, title, status",
            workspace_id, body.title, body.body, text.content_hash(body.body),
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


@app.put("/sources/{source_id}")
async def recheck_source(source_id: UUID, body: SourceIn, workspace_id: Workspace) -> dict[str, bool]:
    """Plays a re-crawl: the same text does nothing, new text waits for approval."""
    new_hash = text.content_hash(body.body)
    async with db.tenant_session(workspace_id) as conn:
        old_hash = await conn.fetchval("SELECT content_hash FROM source WHERE id = $1", source_id)
        if old_hash is None:
            raise HTTPException(404, "Source not found")
        if old_hash == new_hash:
            return {"changed": False}
        await conn.execute(
            "UPDATE source SET body = $1, content_hash = $2, status = 'pending' WHERE id = $3",
            body.body, new_hash, source_id,
        )
    await app.state.queue.enqueue_job("ingest_source", str(workspace_id), str(source_id))
    return {"changed": True}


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


@app.get("/widget.js")
async def widget_script() -> FileResponse:
    return FileResponse(Path(__file__).with_name("static") / "widget.js")


@app.post("/widget", status_code=201)
async def create_widget(body: WidgetIn, workspace_id: Workspace) -> dict[str, str]:
    key = secrets.token_urlsafe(12)
    async with db.tenant_session(workspace_id) as conn:
        await conn.execute(
            "INSERT INTO widget (public_key, workspace_id, allowed_origin) VALUES ($1, $2, $3)",
            key, workspace_id, body.allowed_origin,
        )
    return {"key": key, "embed": f'<script src="http://localhost:8100/widget.js" data-key="{key}"></script>'}


@app.get("/inbox")
async def inbox(workspace_id: Workspace) -> dict[str, object]:
    """What the owner should look at. Test chats are not customers, so they are left out."""
    async with db.tenant_session(workspace_id) as conn:
        tickets = await conn.fetch("SELECT id, name, phone, issue, status FROM handoff ORDER BY created_at DESC")
        unanswered = await conn.fetch(
            "SELECT m.question, count(*) AS times FROM message m"
            " JOIN conversation c ON c.id = m.conversation_id"
            " WHERE m.outcome = 'not_sure' AND c.channel <> 'test'"
            " GROUP BY m.question ORDER BY times DESC LIMIT 20"
        )
        chats = await conn.fetchval("SELECT count(*) FROM conversation WHERE channel <> 'test'")
    return {"chats": chats, "handoffs": [dict(r) for r in tickets], "unanswered": [dict(r) for r in unanswered]}


@app.websocket("/ws/chat")
async def dashboard_chat(websocket: WebSocket) -> None:
    # Browsers do not apply CORS to WebSockets, so check the page's address here
    if websocket.headers.get("origin") != os.environ["PAGE_ORIGIN"]:
        await websocket.close(1008)
        return
    workspace_id = security.read_token(websocket.cookies.get(security.COOKIE))
    if workspace_id is None:
        await websocket.close(4401)
        return
    await chat.serve(websocket, app.state.queue, workspace_id, "test")


@app.websocket("/ws/widget")
async def widget_chat(websocket: WebSocket, key: str = "") -> None:
    async with db.plain_session() as conn:
        widget = await conn.fetchrow("SELECT * FROM resolve_widget($1)", key)
    if widget is None or websocket.headers.get("origin") != widget["allowed_origin"]:
        await websocket.close(1008)
        return
    await chat.serve(websocket, app.state.queue, widget["workspace_id"], "widget_chat")
