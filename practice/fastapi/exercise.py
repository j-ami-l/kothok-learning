"""Guides 02 to 04: build a tiny FastAPI yourself. No library needed."""

import inspect
import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


@dataclass
class Depends:
    """Marks a parameter: "call this function first, and give me its result"."""

    func: Callable[..., Any]


def route(table: dict[tuple[str, str], Callable], method: str, path: str) -> Callable:
    """Return a decorator that writes the function into table[(method, path)].

    The function itself must stay usable, so the decorator returns it.
    """
    raise NotImplementedError


async def solve(func: Callable, done: dict[Callable, Any] | None = None) -> Any:
    """Call func. First solve every parameter whose default is Depends(...).

    Dependencies may have dependencies. Each one runs only once per request:
    remember results in `done`. Functions can be "def" or "async def".
    """
    raise NotImplementedError


def make_app(table: dict[tuple[str, str], Callable]) -> Callable:
    """Return an ASGI app: async def app(scope, receive, send).

    Known route: status 200 and the result as JSON.
    Unknown route: status 404 and {"code": "not_found"}.
    Send two messages: {"type": "http.response.start", "status": ..., "headers": [...]}
    and {"type": "http.response.body", "body": b"..."}. A header is a pair of bytes.
    """
    raise NotImplementedError
