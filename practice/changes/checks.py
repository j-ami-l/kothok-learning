import hashlib


def check_page_changed(m):
    old = hashlib.sha256(b"Fee 60 taka").hexdigest()
    assert not m.page_changed(old, "Fee  60\n taka "), "only spaces changed"
    assert m.page_changed(old, "Fee 70 taka")


def check_fact_diff(m):
    old, new = {"fee": "60", "days": "7", "gift": "yes"}, {"fee": "70", "days": "7", "hours": "9-5"}
    assert m.fact_diff(old, new) == {"fee": ("60", "70"), "gift": ("yes", None), "hours": (None, "9-5")}


def check_next_step(m):
    assert m.next_step({}) == "nothing to do"
    assert m.next_step({"changed": True}) == "ask the owner", "nothing goes live without a person"
    assert m.next_step({"changed": True, "approved": True, "tested": True}) == "fix and test again"
    assert m.next_step(dict.fromkeys(["changed", "approved", "tested", "passed", "published"], True)) == "watch again"
