def check_cache_key(m):
    key = m.cache_key("red", 1, "Delivery  charge?")
    assert key.startswith("ans:red:1:") and len(key) == len("ans:red:1:") + 64
    assert key == m.cache_key("red", 1, " delivery charge? ")
    assert key != m.cache_key("blue", 1, "Delivery charge?"), "another shop would see the answer"
    assert key != m.cache_key("red", 2, "Delivery charge?"), "a new release would get the old answer"


def check_fact_answer(m):
    facts = {"delivery": "60", "delivery outside": "120", "return days": "7"}
    assert m.fact_answer("Delivery cost?", facts) == "60"
    assert m.fact_answer("cost of delivery outside Dhaka?", facts) == "120", "the most exact fact must win (Kothok issue 74)"
    assert m.fact_answer("pizza?", facts) is None
    assert m.fact_answer("delivery and hours", {"delivery": "60", "hours": "9-5"}) is None, "do not guess"


def check_clear_winner(m):
    assert m.clear_winner([0.9, 0.5]) and m.clear_winner([0.9])
    assert not m.clear_winner([0.9, 0.8]) and not m.clear_winner([])
