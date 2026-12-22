"""Lesson 16: jobs that can fail and run again safely."""

from collections.abc import Callable


class TemporaryError(Exception):
    """Trying again may help (the network was down)."""


class PermanentError(Exception):
    """Trying again never helps (the PDF is broken)."""


def wait_seconds(attempt: int) -> int:
    """Wait longer after every failed try: 1 -> 2, 2 -> 4, 3 -> 8."""
    raise NotImplementedError


def save_chunks(database: dict[str, list[str]], source_id: str, chunks: list[str]) -> None:
    """Save the chunks of one source. Running it twice must give the same database (idempotent)."""
    raise NotImplementedError


def run_job(job: Callable[[], None], max_tries: int = 3) -> tuple[str, int]:
    """Run the job until it works. Return (final status, number of tries).

    Works -> "done". TemporaryError -> try again, up to max_tries, then "failed".
    PermanentError -> "failed" at once. The status is never left as "processing".
    """
    raise NotImplementedError
