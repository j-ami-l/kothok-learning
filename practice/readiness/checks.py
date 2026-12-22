def check_readiness(m):
    weights = {"facts": 60, "language": 20, "handoff": 20}
    assert m.readiness([("facts", True), ("facts", False), ("language", True), ("handoff", True)], weights) == 70
    assert m.readiness([("facts", True), ("handoff", False)], weights) == 75
    assert m.readiness([], weights) == 0


def check_blockers(m):
    assert m.blockers(95, {"leak": True}, "ecommerce", False) == []
    assert m.blockers(99, {"leak": False}, "ecommerce", False) == ["critical: leak"], "a high score cannot hide it"
    assert m.blockers(80, {"b": False, "a": False}, "bank", False) == ["score too low", "critical: a", "critical: b", "reviewer needed"]


def check_publish(m):
    before = {1: "live", 2: "ready", 3: "needs_fixes"}
    after = m.publish(before, 2)
    assert after == {1: "retired", 2: "live", 3: "needs_fixes"}
    assert m.publish(after, 1)[1] == "live", "rollback"
    assert before[1] == "live", "do not change the old dict"
    try:
        m.publish(before, 3)
    except ValueError:
        return
    raise AssertionError("needs_fixes must not go live")
