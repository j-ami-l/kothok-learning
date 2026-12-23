"""A small shop API that shows every FastAPI idea Kothok uses. Guides 1 to 3 explain it."""

import asyncio
import threading
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, FastAPI, Header, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field


# ---- lifespan: open things once, close them at the end
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.sources = {1: {"id": 1, "title": "Menu", "status": "done", "secret_key": "s3/red/1"}}
    print("start: opened the store")
    yield
    print("stop: closed the store")


app = FastAPI(title="FastAPI lab", lifespan=lifespan)
router = APIRouter(tags=["sources"])


# ---- schemas: what may come in, what may go out
class SourceIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=200)


class SourceOut(BaseModel):
    id: int
    title: str
    status: Literal["pending", "done"]


# ---- errors: one shape for all of them
class AppError(Exception):
    def __init__(self, status: int, code: str, message: str) -> None:
        self.status, self.code, self.message = status, code, message


@app.exception_handler(AppError)
async def show_error(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse({"code": exc.code, "message": exc.message, "details": {}}, exc.status)


# ---- dependencies: who are you, and which role?
class User(BaseModel):
    name: str
    role: Literal["owner", "viewer"]


USERS = {"red-owner": User(name="Rina", role="owner"), "red-viewer": User(name="Karim", role="viewer")}


async def current_user(x_token: Annotated[str | None, Header()] = None) -> User:
    if x_token not in USERS:
        raise AppError(401, "unauthorized", "Who are you?")
    return USERS[x_token]


def require_role(*roles: str):
    async def check(user: Annotated[User, Depends(current_user)]) -> User:
        if user.role not in roles:
            raise AppError(403, "forbidden", "Your role may not do this")
        return user

    return check


# ---- routes
@router.get("/sources", response_model=list[SourceOut])
async def list_sources(request: Request, user: Annotated[User, Depends(current_user)], limit: int = 20):
    return list(request.app.state.sources.values())[:limit]


@router.get("/sources/{source_id}", response_model=SourceOut)
async def get_source(source_id: int, request: Request, user: Annotated[User, Depends(current_user)]):
    if source_id not in request.app.state.sources:
        raise AppError(404, "not_found", "No such source")
    return request.app.state.sources[source_id]


@router.post("/sources", response_model=SourceOut, status_code=201)
async def add_source(body: SourceIn, request: Request, user: Annotated[User, Depends(require_role("owner"))]):
    store = request.app.state.sources
    store[len(store) + 1] = {"id": len(store) + 1, "title": body.title, "status": "pending", "secret_key": "s3/red/x"}
    return store[len(store)]


app.include_router(router, prefix="/api/v1")


# ---- three ways to wait 100 ms. measure.py compares them
@app.get("/wait/async")
async def wait_async() -> dict[str, str]:
    await asyncio.sleep(0.1)
    return {"thread": threading.current_thread().name}


@app.get("/wait/thread")
def wait_thread() -> dict[str, str]:
    time.sleep(0.1)
    return {"thread": threading.current_thread().name}


@app.get("/wait/blocking")
async def wait_blocking() -> dict[str, str]:
    time.sleep(0.1)  # wrong on purpose: everybody else must wait
    return {"thread": threading.current_thread().name}


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/list/{kind}")
async def big_list(kind: Literal["plain", "model"]):
    rows = [{"id": i, "title": f"Source {i}", "status": "done"} for i in range(1000)]
    return JSONResponse(rows) if kind == "plain" else [SourceOut(**row) for row in rows]


# ---- a "def" dependency runs in a thread, an "async def" one does not
def thread_a() -> int: return 1
def thread_b() -> int: return 1
def thread_c() -> int: return 1
async def loop_a() -> int: return 1
async def loop_b() -> int: return 1
async def loop_c() -> int: return 1


@app.get("/deps/def")
async def deps_def(a: int = Depends(thread_a), b: int = Depends(thread_b), c: int = Depends(thread_c)) -> int:
    return a + b + c


@app.get("/deps/async")
async def deps_async(a: int = Depends(loop_a), b: int = Depends(loop_b), c: int = Depends(loop_c)) -> int:
    return a + b + c


# ---- words one by one: over HTTP, and over a WebSocket
WORDS = "Delivery inside Dhaka costs 60 taka".split()


async def words() -> AsyncIterator[str]:
    for word in WORDS:
        await asyncio.sleep(0.1)
        yield word + " "


@app.get("/stream")
async def stream() -> StreamingResponse:
    return StreamingResponse(words(), media_type="text/plain")


@app.websocket("/ws")
async def chat(socket: WebSocket) -> None:
    await socket.accept()
    try:
        while True:
            await socket.receive_text()
            async for word in words():
                await socket.send_json({"type": "delta", "text": word})
            await socket.send_json({"type": "done"})
    except WebSocketDisconnect:
        pass
