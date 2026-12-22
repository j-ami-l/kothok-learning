"""Lesson 39: the website changed. Is the agent still right?"""

import hashlib


def page_changed(old_hash: str, new_text: str) -> bool:
    """Compare SHA-256 hashes. Spaces and new lines alone are not a change:
    make every run of them one space before hashing. `old_hash` was made in the same way.
    """
    return hashlib.sha256(" ".join(new_text.split()).encode()).hexdigest() != old_hash


def fact_diff(old: dict[str, str], new: dict[str, str]) -> dict[str, tuple[str | None, str | None]]:
    """Return {name: (old value, new value)} for changed, new (None, x) and gone (x, None) facts."""
    names = [*old, *(name for name in new if name not in old)]
    return {name: (old.get(name), new.get(name)) for name in names if old.get(name) != new.get(name)}


def next_step(state: dict[str, bool]) -> str:
    """What happens next? The first False one decides, in this order:

    changed -> "nothing to do", approved -> "ask the owner", tested -> "run tests",
    passed -> "fix and test again", published -> "publish". All True -> "watch again".
    """
    for name, step in (
        ("changed", "nothing to do"), ("approved", "ask the owner"), ("tested", "run tests"),
        ("passed", "fix and test again"), ("published", "publish"),
    ):
        if not state.get(name, False):
            return step
    return "watch again"
