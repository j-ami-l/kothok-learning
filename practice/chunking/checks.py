def check_sentences(m):
    assert m.sentences("দাম ৬০ টাকা। ফ্রি নেই? It is 10.5 taka. Ok!") == ["দাম ৬০ টাকা।", "ফ্রি নেই?", "It is 10.5 taka.", "Ok!"]


def check_pack(m):
    assert m.pack(["aaa", "bbb", "ccc"], 7) == ["aaa bbb", "ccc"]
    assert m.pack(["a" * 20], 7) == ["a" * 20], "a long sentence stays whole"
    assert m.pack([], 7) == []


def check_chunk_page(m):
    page = "Welcome.\n# Delivery\nDhaka costs 60 taka. Outside costs 120 taka.\n# Return\nYou have 7 days."
    assert m.chunk_page(page) == [
        ("", "Welcome."), ("Delivery", "Dhaka costs 60 taka. Outside costs 120 taka."), ("Return", "You have 7 days."),
    ]
