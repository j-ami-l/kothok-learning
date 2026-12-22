def check_make_scenarios(m):
    assert m.make_scenarios({"fee": "60"}, ["hours"]) == [
        {"kind": "known", "ask": "fee", "expect": "60"}, {"kind": "missing", "ask": "hours", "expect": "not_sure"},
    ]


def check_invented_numbers(m):
    assert m.invented_numbers("60 taka in 2 days", "fee 160 taka, 2 days") == ["60"]
    assert m.invented_numbers("hello", "") == []


def check_grade(m):
    asked = []

    def judge(reply):
        asked.append(reply)
        return "please" in reply

    known, missing = {"kind": "known", "expect": "60"}, {"kind": "missing", "expect": "not_sure"}
    assert m.grade(missing, "not_sure", "", "", judge) == (True, "ok")
    assert m.grade(missing, "grounded", "9 to 5", "9 to 5", judge) == (False, "invented answer")
    assert m.grade(known, "grounded", "80 taka", "60 taka", judge) == (False, "invented number")
    assert m.grade(known, "grounded", "It is cheap", "60 taka", judge) == (False, "wrong value")
    assert not asked, "do not pay the judge when a fixed check already failed"
    assert m.grade(known, "grounded", "60 taka please", "60 taka", judge) == (True, "ok")
    assert m.grade(known, "grounded", "60 taka", "60 taka", judge) == (False, "judge said no")
