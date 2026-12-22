"""The Answer Engine: search, check, then stream."""

import asyncio
import os
import re
import time
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from pathlib import Path
from uuid import UUID

from redis.asyncio import Redis

from app import cache, db, packs, text

SEARCH_SQL = Path(__file__).with_name("search.sql").read_text()
MIN_COSINE = 0.35
MIN_LETTERS = 0.45
NOT_SURE_BN = "আমি নিশ্চিত নই, আপনাকে একজন প্রতিনিধির সাথে যুক্ত করছি।"
HANDOFF_BN = "এই বিষয়ে আমাদের একজন প্রতিনিধি আপনাকে সাহায্য করবেন।"
HANDOFF_EN = "One of our people will help you with this."
NOT_SURE_EN = "I am not sure about that. Let me connect you with a person."


@dataclass
class Answer:
    outcome: str
    words: AsyncIterator[str]
    sources: list[str] = field(default_factory=list)
    timings: dict[str, float] = field(default_factory=dict)


def _in_language(question: str, bangla: str, english: str) -> str:
    return bangla if re.search(r"[\u0980-\u09ff]", question) else english


def not_sure_text(question: str) -> str:
    return _in_language(question, NOT_SURE_BN, NOT_SURE_EN)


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


async def search(workspace_id: UUID, question: str, release: int) -> list[dict[str, object]]:
    vector = text.vector_literal(text.embed(question))
    async with db.tenant_session(workspace_id) as conn:
        await conn.execute("SET LOCAL pg_trgm.word_similarity_threshold = 0.2")
        return [dict(row) for row in await conn.fetch(SEARCH_SQL, question, vector, release)]


async def fact_lookup(workspace_id: UUID, question: str, release: int) -> tuple[str | None, list[str]] | None:
    """Match a fact when every word of its name is in the question.

    Returns None for no match, and (None, titles) when approved sources disagree.
    """
    async with db.tenant_session(workspace_id) as conn:
        rows = await conn.fetch(
            "SELECT f.name, f.value, s.title FROM fact f JOIN source s ON s.id = f.source_id"
            " WHERE f.review_status = 'approved'"
            " AND f.release_from <= $1 AND (f.release_to IS NULL OR f.release_to > $1)",
            release,
        )
    asked = question.casefold()
    found = [r for r in rows if all(word in asked for word in r["name"].casefold().split())]
    if not found:
        return None
    values: dict[str, set[str]] = {}
    for row in found:
        values.setdefault(row["name"].casefold(), set()).add(row["value"])
    if any(len(same) > 1 for same in values.values()):
        return None, []
    # The longest name is the most exact match
    found.sort(key=lambda r: len(r["name"]), reverse=True)
    found = [r for r in found if r["name"].casefold() == found[0]["name"].casefold()]
    return f"{found[0]['name']}: {found[0]['value']}", [r["title"] for r in found]


async def _keep(words: AsyncIterator[str], redis: Redis, key: str, titles: list[str]) -> AsyncIterator[str]:
    """Pass the words on, and save the full reply only when it finished."""
    parts = []
    async for word in words:
        parts.append(word)
        yield word
    await cache.put(redis, key, "".join(parts).strip(), titles)


async def answer(workspace_id: UUID, question: str, redis: Redis, release: int, vertical: str) -> Answer:
    question = text.clean(question)
    # Rules come before search: these questions never reach the model
    if packs.needs_human(vertical, question):
        return Answer("handoff", _words(_in_language(question, HANDOFF_BN, HANDOFF_EN)))
    start = time.perf_counter()
    timings: dict[str, float] = {}

    def lap(name: str) -> None:
        timings[name] = round((time.perf_counter() - start) * 1000, 1)

    key = cache.key(workspace_id, release, question)
    # Start all three now; the first good answer cancels the rest
    fact_task = asyncio.create_task(fact_lookup(workspace_id, question, release))
    search_task = asyncio.create_task(search(workspace_id, question, release))
    try:
        hit = await cache.get(redis, key)
        lap("cache_ms")
        if hit is not None:
            return Answer("cache_hit", _words(str(hit["reply"])), list(hit["sources"]), timings)
        fact = await fact_task
        lap("fact_ms")
        if fact is not None and fact[0] is None:
            # Never pick one of two different values
            return Answer("not_sure", _words(not_sure_text(question)), timings=timings)
        if fact is not None:
            return Answer("fact_hit", _words(fact[0]), fact[1], timings)
        chunks = await search_task
        lap("search_ms")
    finally:
        fact_task.cancel()
        search_task.cancel()

    # RRF only knows the order. These scores say if the best match is really related.
    good = [c for c in chunks if c["cosine"] >= MIN_COSINE or c["letters"] >= MIN_LETTERS]
    if not good:
        return Answer("not_sure", _words(not_sure_text(question)), timings=timings)
    context = "\n".join(str(c["content"]) for c in good)
    titles = list(dict.fromkeys(str(c["title"]) for c in good))
    return Answer("grounded", _keep(_fake_llm(question, context), redis, key, titles), titles, timings)
