"""Lesson 32: one score, and gates that no score can open."""


def readiness(results: list[tuple[str, bool]], weights: dict[str, int]) -> int:
    """`results` is (kind, passed). Return a weighted score from 0 to 100, rounded.

    Kinds with no results are left out, so their weight does not count.
    No results at all -> 0.
    """
    earned = possible = 0.0
    for kind, weight in weights.items():
        marks = [passed for k, passed in results if k == kind]
        if marks:
            earned += weight * sum(marks) / len(marks)
            possible += weight
    return round(100 * earned / possible) if possible else 0


def blockers(score: int, critical: dict[str, bool], vertical: str, reviewer_ok: bool, needed: int = 90) -> list[str]:
    """Return the reasons why this version may not go live, in this order.

    "score too low" when score < needed
    "critical: <name>" for each failed critical test, sorted by name
    "reviewer needed" for bank and islamic without reviewer approval
    """
    reasons = ["score too low"] if score < needed else []
    reasons += [f"critical: {name}" for name in sorted(critical) if not critical[name]]
    if vertical in {"bank", "islamic"} and not reviewer_ok:
        reasons.append("reviewer needed")
    return reasons


def publish(versions: dict[int, str], number: int) -> dict[int, str]:
    """Make version `number` live and return a new dict. The version that was live becomes "retired".

    Only "ready" (publish) or "retired" (rollback) may go live, else raise ValueError.
    """
    if versions.get(number) not in {"ready", "retired"}:
        raise ValueError(f"version {number} cannot go live")
    result = {n: "retired" if status == "live" else status for n, status in versions.items()}
    result[number] = "live"
    return result
