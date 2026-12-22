"""Lesson 14: prove who is asking."""

import hashlib
import hmac


def token_to_store(token: str) -> str:
    """Return the SHA-256 hex of a session token.

    Kothok saves this in the database, never the token. A stolen database is then useless for login.
    """
    return hashlib.sha256(token.encode()).hexdigest()


def read_signed(cookie: str, secret: str) -> str | None:
    """A signed cookie looks like `value.signature`. Return the value, or None if it was changed.

    The signature is HMAC-SHA256 (hex) of the value. Compare with hmac.compare_digest.
    """
    value, dot, signature = cookie.rpartition(".")
    if not dot:
        return None
    good = hmac.new(secret.encode(), value.encode(), hashlib.sha256).hexdigest()
    return value if hmac.compare_digest(good.encode(), signature.encode()) else None


def allow(method: str, cookies: dict[str, str], headers: dict[str, str], role: str, allowed: set[str]) -> int:
    """Return the HTTP status for a request.

    401: no `session` cookie.
    403: a changing request (POST, PUT, PATCH, DELETE) where the `csrf` cookie is missing
         or is not equal to the `X-CSRF-Token` header.
    403: the role is not in `allowed`.
    200: everything is fine.
    """
    if not cookies.get("session"):
        return 401
    if method in {"POST", "PUT", "PATCH", "DELETE"}:
        cookie, header = cookies.get("csrf", ""), headers.get("X-CSRF-Token", "")
        if not cookie or not hmac.compare_digest(cookie.encode(), header.encode()):
            return 403
    return 200 if role in allowed else 403
