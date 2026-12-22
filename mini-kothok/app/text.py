"""Text helpers: clean, chunk, and a toy embedding."""

import hashlib
import math
import re
import unicodedata

DIMENSIONS = 256


def clean(text: str) -> str:
    return unicodedata.normalize("NFC", text).strip()


def content_hash(value: str) -> str:
    return hashlib.sha256(clean(value).encode()).hexdigest()


def chunk(title: str, body: str, max_chars: int = 400) -> list[str]:
    """Join sentences until a chunk is full. The title is repeated in every chunk."""
    sentences = [s.strip() for s in re.split(r"(?<=[।.?!])\s+|\n+", clean(body)) if s.strip()]
    chunks: list[str] = []
    current = ""
    for sentence in sentences:
        if current and len(current) + len(sentence) + 1 > max_chars:
            chunks.append(current)
            current = sentence
        else:
            current = f"{current}\n{sentence}".strip()
    if current:
        chunks.append(current)
    return [f"{clean(title)}\n{part}" for part in chunks]


def embed(text: str) -> list[float]:
    """Toy: count 3-letter pieces. A real model understands meaning, this only sees letters."""
    vector = [0.0] * DIMENSIONS
    for word in re.findall(r"[\w\u0980-\u09ff]+", clean(text).casefold()):
        padded = f"  {word} "
        for i in range(len(padded) - 2):
            digest = hashlib.md5(padded[i : i + 3].encode()).digest()
            vector[digest[0]] += 1.0
    length = math.sqrt(sum(x * x for x in vector)) or 1.0
    return [x / length for x in vector]


def vector_literal(vector: list[float]) -> str:
    return "[" + ",".join(f"{x:.6f}" for x in vector) + "]"
