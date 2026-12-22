"""Lesson 33: two languages, and a list that never goes back in time."""


def flat_keys(messages: dict, prefix: str = "") -> set[str]:
    """{"nav": {"home": "Home"}} -> {"nav.home"}. The nesting can be deep."""
    keys: set[str] = set()
    for name, value in messages.items():
        path = prefix + name
        keys |= flat_keys(value, path + ".") if isinstance(value, dict) else {path}
    return keys


def missing_translations(bn: dict, en: dict) -> dict[str, list[str]]:
    """Return {"bn": keys only in en, "en": keys only in bn}, both sorted."""
    one, two = flat_keys(bn), flat_keys(en)
    return {"bn": sorted(two - one), "en": sorted(one - two)}


def shown_list(replies: list[tuple[int, list[str]]]) -> list[str]:
    """The page asks for the list again and again. Replies can come back in the wrong order.

    `replies` is (request number, list) in the order they arrived. Return what the page must show
    at the end: ignore every reply older than the newest one already shown.
    """
    newest, shown = -1, []
    for number, items in replies:
        if number > newest:
            newest, shown = number, items
    return shown
