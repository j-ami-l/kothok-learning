def check_supported(m):
    page = "Delivery in Dhaka costs 60 taka."
    assert m.supported("60 taka", "costs 60 taka", page)
    assert not m.supported("80 taka", "costs 60 taka", page), "value not in the snippet"
    assert not m.supported("80 taka", "costs 80 taka", page), "the model invented the snippet"
    assert not m.supported("", "costs", page)


def check_find_missing(m):
    assert m.find_missing(["price", "return", "hours"], {"price": "60", "hours": ""}) == ["return", "hours"]


def check_find_conflicts(m):
    found = [("fee", "60 Taka", "page"), ("fee", "60  taka", "faq"), ("fee", "80 taka", "pdf"), ("days", "7", "page"), ("days", "7", "pdf")]
    assert m.find_conflicts(found) == {"fee": {"60 Taka": ["page", "faq"], "80 taka": ["pdf"]}}
