def check_valid_in(m):
    row = m.Row("fee", "60", 2, 4)
    assert [m.valid_in(row, r) for r in (1, 2, 3, 4)] == [False, True, True, False]
    assert m.valid_in(m.Row("fee", "60", 2), 99)


def check_knowledge(m):
    rows = [m.Row("fee", "60", 1, 3), m.Row("fee", "70", 3), m.Row("days", "7", 1)]
    assert m.knowledge(rows, 2) == {"fee": "60", "days": "7"}
    assert m.knowledge(rows, 3) == {"fee": "70", "days": "7"}


def check_approve_change(m):
    before = [m.Row("fee", "60", 1), m.Row("days", "7", 1)]
    after = m.approve_change(before, "fee", "70", 2)
    assert m.knowledge(after, 1) == {"fee": "60", "days": "7"}, "the live version must not change"
    assert m.knowledge(after, 2) == {"fee": "70", "days": "7"}
    assert m.knowledge(m.approve_change(after, "days", None, 3), 3) == {"fee": "70"}
    assert before[0].release_to is None, "do not change the old list"
