"""Facts, approval, knowledge releases and agent versions (F3 and F5 in Kothok)."""

import re
from uuid import UUID

import asyncpg
from fastapi import HTTPException

from app import db, packs, text

# What each kind of business is expected to publish
EXPECTED = {
    "ecommerce": {"delivery": ("delivery", "ডেলিভারি"), "return": ("return", "ফেরত")},
    "bank": {"hotline": ("hotline", "হটলাইন"), "account": ("account", "একাউন্ট")},
    "islamic": {"contact": ("contact", "যোগাযোগ")},
}
_FACT_LINE = re.compile(r"^\s*([^:\n]{2,80}):\s*(\S.{0,200})$", re.MULTILINE)


def extract(body: str) -> list[tuple[str, str, str]]:
    """Find 'name: value' lines. The real product asks a model, then checks the result."""
    return [(m[1].strip(), m[2].strip(), m[0].strip()) for m in _FACT_LINE.finditer(text.clean(body))]


async def review(workspace_id: UUID) -> dict[str, object]:
    """Everything a person must look at before approving."""
    async with db.tenant_session(workspace_id) as conn:
        rows = await conn.fetch(
            "SELECT f.id, f.source_id, f.name, f.value, f.snippet, f.review_status, s.title"
            " FROM fact f JOIN source s ON s.id = f.source_id"
            " WHERE f.review_status = 'pending'"
            " OR (f.review_status = 'approved' AND f.release_to IS NULL) ORDER BY f.name"
        )
        vertical = await conn.fetchval("SELECT vertical FROM workspace")
    facts = [dict(row) for row in rows]
    by_name: dict[str, list[dict[str, object]]] = {}
    for fact in facts:
        by_name.setdefault(str(fact["name"]).casefold(), []).append(fact)
    changes, conflicts = [], []
    for same in by_name.values():
        for source_id in {f["source_id"] for f in same}:
            mine = [f for f in same if f["source_id"] == source_id]
            old = [f["value"] for f in mine if f["review_status"] == "approved"]
            new = [f["value"] for f in mine if f["review_status"] == "pending"]
            if old and new and old != new:
                changes.append({"name": mine[0]["name"], "old": old[0], "new": new[0]})
        # Compare the newest value of each source
        newest = {f["source_id"]: f for f in sorted(same, key=lambda f: f["review_status"] == "pending")}
        if len({f["value"] for f in newest.values()}) > 1:
            conflicts.append([{"title": f["title"], "value": f["value"]} for f in newest.values()])
    names = " ".join(by_name)
    missing = [key for key, words in EXPECTED[vertical].items() if not any(w in names for w in words)]
    return {"facts": facts, "changes": changes, "conflicts": conflicts, "missing": missing}


async def approve(workspace_id: UUID, source_id: UUID) -> dict[str, int]:
    """Approve one source: new release, old rows end, new draft version."""
    async with db.tenant_session(workspace_id) as conn:
        # Updating this row first makes approvals in one workspace take turns
        release = await conn.fetchval("UPDATE workspace SET release = release + 1 RETURNING release")
        ready = await conn.fetchval("SELECT status = 'done' FROM source WHERE id = $1", source_id)
        waiting = await conn.fetchval(
            "SELECT count(*) FROM chunk WHERE source_id = $1 AND review_status = 'pending'", source_id
        )
        if not ready or not waiting:
            raise HTTPException(404, "No text to approve yet")
        clash = await conn.fetchrow(
            "SELECT new.name, new.value, old.value AS other, s.title FROM fact new"
            " JOIN fact old ON lower(old.name) = lower(new.name) AND old.value <> new.value"
            "  AND old.source_id <> new.source_id"
            "  AND old.review_status = 'approved' AND old.release_to IS NULL"
            " JOIN source s ON s.id = old.source_id"
            " WHERE new.source_id = $1 AND new.review_status = 'pending' LIMIT 1",
            source_id,
        )
        if clash is not None:
            raise HTTPException(
                409, f"{clash['name']}: {clash['value']} here, but {clash['other']} in {clash['title']}"
            )
        for table in ("chunk", "fact"):
            await conn.execute(
                f"UPDATE {table} SET release_to = $1"
                " WHERE source_id = $2 AND review_status = 'approved' AND release_to IS NULL",
                release, source_id,
            )
            await conn.execute(
                f"UPDATE {table} SET review_status = 'approved', release_from = $1"
                " WHERE source_id = $2 AND review_status = 'pending'",
                release, source_id,
            )
        number = await conn.fetchval(
            "INSERT INTO agent_version (workspace_id, number, release)"
            " SELECT $1, coalesce(max(number), 0) + 1, $2 FROM agent_version RETURNING number",
            workspace_id, release,
        )
    return {"release": release, "version": number}


async def versions(workspace_id: UUID) -> list[dict[str, object]]:
    async with db.tenant_session(workspace_id) as conn:
        rows = await conn.fetch("SELECT number, release, status, reviewer_approved FROM agent_version ORDER BY number DESC")
    return [dict(row) for row in rows]


async def make_live(workspace_id: UUID, number: int) -> dict[str, int]:
    """Publish a new version, or restore an old one. Both are one small status change."""
    try:
        async with db.tenant_session(workspace_id) as conn:
            vertical = await conn.fetchval("SELECT vertical FROM workspace")
            approved = await conn.fetchval(
                "SELECT reviewer_approved FROM agent_version WHERE number = $1", number
            )
            if vertical in packs.NEEDS_REVIEWER and not approved:
                raise HTTPException(409, "A reviewer must approve this version first")
            await conn.execute(
                "UPDATE agent_version SET status = 'retired' WHERE status = 'live' AND number <> $1", number
            )
            done = await conn.fetchval(
                "UPDATE agent_version SET status = 'live'"
                " WHERE number = $1 AND status IN ('ready', 'retired') RETURNING number",
                number,
            )
            if done is None:
                raise HTTPException(409, "Only a ready or an older live version can go live")
    except asyncpg.UniqueViolationError as exc:
        raise HTTPException(409, "Another version went live at the same time") from exc
    return {"live_version": number}


async def reviewer_approve(workspace_id: UUID, number: int) -> dict[str, int]:
    async with db.tenant_session(workspace_id) as conn:
        done = await conn.fetchval(
            "UPDATE agent_version SET reviewer_approved = true"
            " WHERE number = $1 AND status = 'ready' RETURNING number", number,
        )
    if done is None:
        raise HTTPException(409, "Only a ready version can be approved")
    return {"approved_version": number}


async def live_policy(workspace_id: UUID) -> tuple[int, str]:
    """Release and business type. Release 0 means nothing is live, and no row is valid in it."""
    async with db.tenant_session(workspace_id) as conn:
        release = await conn.fetchval("SELECT release FROM agent_version WHERE status = 'live'")
        return release or 0, await conn.fetchval("SELECT vertical FROM workspace")
