"""Lesson 32: one score, and gates that no score can open."""


def readiness(results: list[tuple[str, bool]], weights: dict[str, int]) -> int:
    """`results` is (kind, passed). Return a weighted score from 0 to 100, rounded.

    Kinds with no results are left out, so their weight does not count.
    No results at all -> 0.
    """
    raise NotImplementedError


def blockers(score: int, critical: dict[str, bool], vertical: str, reviewer_ok: bool, needed: int = 90) -> list[str]:
    """Return the reasons why this version may not go live, in this order.

    "score too low" when score < needed
    "critical: <name>" for each failed critical test, sorted by name
    "reviewer needed" for bank and islamic without reviewer approval
    """
    raise NotImplementedError


def publish(versions: dict[int, str], number: int) -> dict[int, str]:
    """Make version `number` live and return a new dict. The version that was live becomes "retired".

    Only "ready" (publish) or "retired" (rollback) may go live, else raise ValueError.
    """
    raise NotImplementedError
