"""One chat loop for the dashboard and the widget (F8 and F10 in Kothok)."""

import logging
from typing import Literal
from uuid import UUID, uuid4

from fastapi import WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field, ValidationError
from redis.asyncio import Redis

from app import answers, db, knowledge

log = logging.getLogger("uvicorn.error")
MAX_PER_MINUTE = 20
NOT_SURE_LIMIT = 2


class ClientMessage(BaseModel):
    type: Literal["question", "contact"] = "question"
    text: str = Field(default="", max_length=2000)
    name: str = Field(default="", max_length=100)
    phone: str = Field(default="", max_length=30)


async def too_many(redis: Redis, name: str) -> bool:
    key = f"mini:rate:{name}"
    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, 60)
    return count > MAX_PER_MINUTE


async def _start(workspace_id: UUID, channel: str) -> UUID:
    async with db.tenant_session(workspace_id) as conn:
        return await conn.fetchval(
            "INSERT INTO conversation (workspace_id, channel) VALUES ($1, $2) RETURNING id",
            workspace_id, channel,
        )


async def _save(workspace_id: UUID, conversation_id: UUID, question: str, reply: str, outcome: str) -> None:
    async with db.tenant_session(workspace_id) as conn:
        await conn.execute(
            "INSERT INTO message (workspace_id, conversation_id, question, reply, outcome)"
            " VALUES ($1, $2, $3, $4, $5)", workspace_id, conversation_id, question, reply, outcome,
        )


async def _ticket(workspace_id: UUID, conversation_id: UUID, msg: ClientMessage, issue: str) -> None:
    async with db.tenant_session(workspace_id) as conn:
        await conn.execute(
            "INSERT INTO handoff (workspace_id, conversation_id, name, phone, issue)"
            " VALUES ($1, $2, $3, $4, $5)", workspace_id, conversation_id, msg.name, msg.phone, issue,
        )


async def serve(websocket: WebSocket, redis: Redis, workspace_id: UUID, channel: str) -> None:
    await websocket.accept()
    visitor = uuid4()
    conversation_id: UUID | None = None
    not_sure_count = 0
    last_question = ""
    try:
        while True:
            try:
                msg = ClientMessage.model_validate_json(await websocket.receive_text())
            except ValidationError:
                await websocket.send_json({"type": "error", "message": "Bad message"})
                continue
            try:
                if msg.type == "contact":
                    if conversation_id is None or not (msg.name.strip() and msg.phone.strip()):
                        await websocket.send_json({"type": "error", "message": "Name and phone are needed"})
                        continue
                    await _ticket(workspace_id, conversation_id, msg, last_question)
                    await websocket.send_json({"type": "ticket"})
                    continue
                if not msg.text.strip():
                    await websocket.send_json({"type": "error", "message": "Bad message"})
                    continue
                if await too_many(redis, str(visitor)):
                    await websocket.send_json({"type": "error", "message": "Too many messages, please wait"})
                    continue
                conversation_id = conversation_id or await _start(workspace_id, channel)
                last_question = msg.text
                # Read per question, so a publish applies in the middle of a chat
                release, vertical = await knowledge.live_policy(workspace_id)
                result = await answers.answer(workspace_id, msg.text, redis, release, vertical)
                parts = []
                async for word in result.words:
                    parts.append(word)
                    await websocket.send_json({"type": "delta", "text": word})
                not_sure_count = not_sure_count + 1 if result.outcome == "not_sure" else 0
                await websocket.send_json({
                    "type": "done", "outcome": result.outcome,
                    "sources": result.sources, "timings": result.timings,
                    "ask_contact": result.outcome == "handoff" or not_sure_count >= NOT_SURE_LIMIT,
                })
                # Saved after the answer, so the customer never waits for it
                await _save(workspace_id, conversation_id, msg.text, "".join(parts).strip(), result.outcome)
            except WebSocketDisconnect:
                raise
            except Exception:
                # One failed answer must not close the chat
                log.exception("answer failed")
                await websocket.send_json({"type": "error", "message": "Answer failed"})
    except WebSocketDisconnect:
        pass
