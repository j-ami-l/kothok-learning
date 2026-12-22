"""Lesson 15: never trust an uploaded file."""

import re

MAX_BYTES = 20 * 1024 * 1024


def size_ok(data: bytes) -> bool:
    """A file may have 1 byte up to MAX_BYTES (including MAX_BYTES)."""
    raise NotImplementedError


def real_kind(filename: str, data: bytes) -> str | None:
    """Return "pdf" or "txt" only when the ending AND the real bytes agree, else None.

    A PDF starts with b"%PDF". A .txt file must be valid UTF-8.
    """
    raise NotImplementedError


def storage_key(workspace_id: str, source_id: str, filename: str) -> str:
    """Return `<workspace>/sources/<source>/<safe name>`.

    Safe name: only the part after the last / or \\, without starting dots, and every run of
    characters outside A-Z a-z 0-9 . _ - becomes one _. An empty name becomes "upload".
    """
    raise NotImplementedError
