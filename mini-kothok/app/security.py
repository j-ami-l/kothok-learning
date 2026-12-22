"""Signed login cookie (like Kothok's dev login). Not for production."""

import hashlib
import hmac
import os
from uuid import UUID

from fastapi import HTTPException, Request

COOKIE = "mini_session"


def _sign(value: str) -> str:
    return hmac.new(os.environ["SESSION_SECRET"].encode(), value.encode(), hashlib.sha256).hexdigest()


def make_token(workspace_id: UUID | str) -> str:
    return f"{workspace_id}.{_sign(str(workspace_id))}"


def read_token(token: str | None) -> UUID | None:
    if not token or "." not in token:
        return None
    value, signature = token.rsplit(".", 1)
    if not hmac.compare_digest(signature.encode(), _sign(value).encode()):
        return None
    return UUID(value)


def current_workspace(request: Request) -> UUID:
    workspace_id = read_token(request.cookies.get(COOKIE))
    if workspace_id is None:
        raise HTTPException(401, "Please log in")
    return workspace_id
