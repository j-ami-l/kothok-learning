"""Lesson 15: never trust an uploaded file."""

import re

MAX_BYTES = 20 * 1024 * 1024


def size_ok(data: bytes) -> bool:
    """A file may have 1 byte up to MAX_BYTES (including MAX_BYTES)."""
    return 0 < len(data) <= MAX_BYTES


def real_kind(filename: str, data: bytes) -> str | None:
    """Return "pdf" or "txt" only when the ending AND the real bytes agree, else None.

    A PDF starts with b"%PDF". A .txt file must be valid UTF-8.
    """
    ending = filename.lower().rpartition(".")[2]
    if ending == "pdf":
        return "pdf" if data.startswith(b"%PDF") else None
    if ending == "txt":
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            return None
        return "txt"
    return None


def storage_key(workspace_id: str, source_id: str, filename: str) -> str:
    """Return `<workspace>/sources/<source>/<safe name>`.

    Safe name: only the part after the last / or \\, without starting dots, and every run of
    characters outside A-Z a-z 0-9 . _ - becomes one _. An empty name becomes "upload".
    """
    name = filename.replace("\\", "/").rpartition("/")[2].lstrip(".")
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name) or "upload"
    return f"{workspace_id}/sources/{source_id}/{name}"
