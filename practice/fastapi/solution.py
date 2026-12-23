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
    def save(func: Callable) -> Callable:
        table[(method, path)] = func
        return func

    return save


async def solve(func: Callable, done: dict[Callable, Any] | None = None) -> Any:
    done = {} if done is None else done
    if func in done:
        return done[func]
    values = {}
    for name, parameter in inspect.signature(func).parameters.items():
        if isinstance(parameter.default, Depends):
            values[name] = await solve(parameter.default.func, done)
    result = func(**values)
    if inspect.isawaitable(result):
        result = await result
    done[func] = result
    return result


def make_app(table: dict[tuple[str, str], Callable]) -> Callable:
    async def app(scope: dict, receive: Callable, send: Callable) -> None:
        func = table.get((scope["method"], scope["path"]))
        status, data = (200, await solve(func)) if func else (404, {"code": "not_found"})
        await send({"type": "http.response.start", "status": status,
                    "headers": [(b"content-type", b"application/json")]})
        await send({"type": "http.response.body", "body": json.dumps(data).encode()})

    return app
