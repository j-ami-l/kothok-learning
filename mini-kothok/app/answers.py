"""The Answer Engine: search, check, then stream."""

import asyncio
import os
import re
import time
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from pathlib import Path
from uuid import UUID

from app import db, text

SEARCH_SQL = Path(__file__).with_name("search.sql").read_text()
MIN_COSINE = 0.35
MIN_LETTERS = 0.45
NOT_SURE_BN = "আমি নিশ্চিত নই, আপনাকে একজন প্রতিনিধির সাথে যুক্ত করছি।"
NOT_SURE_EN = "I am not sure about that. Let me connect you with a person."


@dataclass
class Answer:
    outcome: str
    words: AsyncIterator[str]
    sources: list[str] = field(default_factory=list)
    timings: dict[str, float] = field(default_factory=dict)


def not_sure_text(question: str) -> str:
    return NOT_SURE_BN if re.search(r"[\u0980-\u09ff]", question) else NOT_SURE_EN


async def _words(reply: str) -> AsyncIterator[str]:
    for word in reply.split(" "):
        yield word + " "


async def _fake_llm(question: str, context: str) -> AsyncIterator[str]:
    """Waits like a hosted model, then repeats the best sentence from the context."""
    await asyncio.sleep(int(os.environ.get("FAKE_LLM_MS", "400")) / 1000)
    sentences = [s for s in re.split(r"(?<=[।.?!])\s+|\n", context) if s]
    asked = text.embed(question)
    best = max(sentences, key=lambda s: sum(a * b for a, b in zip(asked, text.embed(s), strict=True)))
    async for word in _words(best):
        await asyncio.sleep(0.02)
        yield word


async def search(workspace_id: UUID, question: str) -> list[dict[str, object]]:
    vector = text.vector_literal(text.embed(question))
    async with db.tenant_session(workspace_id) as conn:
        await conn.execute("SET LOCAL pg_trgm.word_similarity_threshold = 0.2")
        return [dict(row) for row in await conn.fetch(SEARCH_SQL, question, vector)]


async def answer(workspace_id: UUID, question: str) -> Answer:
    question = text.clean(question)
    start = time.perf_counter()
    chunks = await search(workspace_id, question)
    timings = {"search_ms": round((time.perf_counter() - start) * 1000, 1)}
    # RRF only knows the order. These scores say if the best match is really related.
    good = [c for c in chunks if c["cosine"] >= MIN_COSINE or c["letters"] >= MIN_LETTERS]
    if not good:
        return Answer("not_sure", _words(not_sure_text(question)), timings=timings)
    context = "\n".join(str(c["content"]) for c in good)
    titles = list(dict.fromkeys(str(c["title"]) for c in good))
    return Answer("grounded", _fake_llm(question, context), titles, timings)
