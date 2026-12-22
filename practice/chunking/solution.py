"""Lesson 19: cut text into pieces that still make sense."""

import re


def sentences(text: str) -> list[str]:
    """Split after । . ? ! when a space or new line follows. "10.5 taka" must stay together."""
    return [s.strip() for s in re.split(r"(?<=[।.?!])\s+", text) if s.strip()]


def pack(parts: list[str], max_chars: int) -> list[str]:
    """Join sentences with a space until the next one does not fit. Never cut a sentence."""
    chunks: list[str] = []
    for part in parts:
        if chunks and len(chunks[-1]) + 1 + len(part) <= max_chars:
            chunks[-1] += " " + part
        else:
            chunks.append(part)
    return chunks


def chunk_page(markdown: str, max_chars: int = 200) -> list[tuple[str, str]]:
    """Return (heading, chunk) pairs. A line starting with "# " starts a new section.

    Never mix two sections in one chunk. Text before the first heading has the heading "".
    """
    result: list[tuple[str, str]] = []
    heading, lines = "", []

    def close() -> None:
        result.extend((heading, c) for c in pack(sentences("\n".join(lines)), max_chars))
        lines.clear()

    for line in markdown.splitlines():
        if line.startswith("# "):
            close()
            heading = line[2:].strip()
        else:
            lines.append(line)
    close()
    return result
