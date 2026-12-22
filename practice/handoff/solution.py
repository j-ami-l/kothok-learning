"""Lesson 38: know when to call a human."""


def needs_handoff(message: str, not_sure_in_a_row: int, words: list[str]) -> str | None:
    """Return the reason, or None. "asked" if the message has one of the words (any case),
    else "not sure twice" if the count is 2 or more.
    """
    if any(word.casefold() in message.casefold() for word in words):
        return "asked"
    return "not sure twice" if not_sure_in_a_row >= 2 else None


def move_ticket(status: str, new: str) -> str:
    """Allowed: open -> in_progress -> closed, and closed -> open (the customer came back).

    Return the new status, or raise ValueError.
    """
    if (status, new) not in {("open", "in_progress"), ("in_progress", "closed"), ("closed", "open")}:
        raise ValueError(f"{status} cannot become {new}")
    return new


def top_unanswered(messages: list[dict[str, str]], limit: int = 3) -> list[tuple[str, int]]:
    """Count questions with outcome "not_sure", but not from channel "test".

    The same question with other capitals, spaces or a ? at the end is one question.
    Return (question, count), most asked first, equal counts by name.
    """
    counts: dict[str, int] = {}
    for message in messages:
        if message["outcome"] == "not_sure" and message["channel"] != "test":
            question = " ".join(message["text"].casefold().rstrip("? ").split())
            counts[question] = counts.get(question, 0) + 1
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:limit]
