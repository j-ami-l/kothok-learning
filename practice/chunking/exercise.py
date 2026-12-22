"""Lesson 19: cut text into pieces that still make sense."""

import re


def sentences(text: str) -> list[str]:
    """Split after । . ? ! when a space or new line follows. "10.5 taka" must stay together."""
    raise NotImplementedError


def pack(parts: list[str], max_chars: int) -> list[str]:
    """Join sentences with a space until the next one does not fit. Never cut a sentence."""
    raise NotImplementedError


def chunk_page(markdown: str, max_chars: int = 200) -> list[tuple[str, str]]:
    """Return (heading, chunk) pairs. A line starting with "# " starts a new section.

    Never mix two sections in one chunk. Text before the first heading has the heading "".
    """
    raise NotImplementedError
