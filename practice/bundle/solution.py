"""Lesson 35: every kilobyte is time on a slow phone."""

import gzip


def gzip_kb(content: bytes) -> float:
    """Size after gzip (level 9) in KB (1 KB = 1024 bytes), one decimal. This is what travels."""
    return round(len(gzip.compress(content, 9)) / 1024, 1)


def download_ms(kilobytes: float, megabits_per_second: float) -> float:
    """Milliseconds to download. 1 KB = 1024 * 8 bits, 1 megabit = 1,000,000 bits."""
    return kilobytes * 1024 * 8 / (megabits_per_second * 1_000_000) * 1000


def first_load(start: str, imports: dict[str, dict[str, list[str]]]) -> set[str]:
    """Return every file the browser needs at the start.

    imports[file] = {"now": [...], "later": [...]}. "later" files (dynamic import) load only on a click.
    Files may import each other in a circle.
    """
    needed: set[str] = set()
    todo = [start]
    while todo:
        file = todo.pop()
        if file not in needed:
            needed.add(file)
            todo += imports.get(file, {}).get("now", [])
    return needed
