def check_needs_handoff(m):
    words = ["human", "মানুষ"]
    assert m.needs_handoff("A HUMAN please", 0, words) == "asked"
    assert m.needs_handoff("price?", 2, words) == "not sure twice"
    assert m.needs_handoff("price?", 1, words) is None


def check_move_ticket(m):
    assert m.move_ticket("open", "in_progress") == "in_progress" and m.move_ticket("closed", "open") == "open"
    try:
        m.move_ticket("open", "closed")
    except ValueError:
        return
    raise AssertionError("nobody worked on it, so it cannot close")


def check_top_unanswered(m):
    def msg(text, outcome="not_sure", channel="widget"):
        return {"text": text, "outcome": outcome, "channel": channel}

    messages = [msg("EMI?"), msg("emi"), msg("Open  Friday?"), msg("open friday"), msg("a"), msg("x", "grounded"), msg("t", channel="test")]
    assert m.top_unanswered(messages, 2) == [("emi", 2), ("open friday", 2)]
