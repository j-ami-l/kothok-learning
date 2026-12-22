"""Lesson 38: know when to call a human."""


def needs_handoff(message: str, not_sure_in_a_row: int, words: list[str]) -> str | None:
    """Return the reason, or None. "asked" if the message has one of the words (any case),
    else "not sure twice" if the count is 2 or more.
    """
    raise NotImplementedError


def move_ticket(status: str, new: str) -> str:
    """Allowed: open -> in_progress -> closed, and closed -> open (the customer came back).

    Return the new status, or raise ValueError.
    """
    raise NotImplementedError


def top_unanswered(messages: list[dict[str, str]], limit: int = 3) -> list[tuple[str, int]]:
    """Count questions with outcome "not_sure", but not from channel "test".

    The same question with other capitals, spaces or a ? at the end is one question.
    Return (question, count), most asked first, equal counts by name.
    """
    raise NotImplementedError
