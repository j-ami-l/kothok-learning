def check_contains_answer(m):
    assert m.contains_answer("চার্জ ৬০ টাকা", ["60"])
    assert m.contains_answer("Takes 2 Days, 60 taka", ["60", "days"])
    assert not m.contains_answer("60 taka", ["60", "days"])


def check_accuracy_by(m):
    results = [{"lang": "en", "passed": True}, {"lang": "bn", "passed": True}, {"lang": "bn", "passed": False}, {"lang": "bn", "passed": False}]
    assert m.accuracy_by(results, "lang") == {"en": 100.0, "bn": 33.3}


def check_got_worse(m):
    assert m.got_worse({"q3": True, "q1": True, "q2": False}, {"q1": False, "q2": True}) == ["q1", "q3"]
