"""Lesson 14: prove who is asking."""

import hashlib
import hmac


def token_to_store(token: str) -> str:
    """Return the SHA-256 hex of a session token.

    Kothok saves this in the database, never the token. A stolen database is then useless for login.
    """
    raise NotImplementedError


def read_signed(cookie: str, secret: str) -> str | None:
    """A signed cookie looks like `value.signature`. Return the value, or None if it was changed.

    The signature is HMAC-SHA256 (hex) of the value. Compare with hmac.compare_digest.
    """
    raise NotImplementedError


def allow(method: str, cookies: dict[str, str], headers: dict[str, str], role: str, allowed: set[str]) -> int:
    """Return the HTTP status for a request.

    401: no `session` cookie.
    403: a changing request (POST, PUT, PATCH, DELETE) where the `csrf` cookie is missing
         or is not equal to the `X-CSRF-Token` header.
    403: the role is not in `allowed`.
    200: everything is fine.
    """
    raise NotImplementedError
