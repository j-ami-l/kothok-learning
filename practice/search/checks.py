def check_similarity(m):
    assert abs(m.similarity([1, 0], [2, 0]) - 1) < 1e-9, "the same direction is 1"
    assert abs(m.similarity([1, 0], [0, 5])) < 1e-9
    assert m.similarity([0, 0], [1, 1]) == 0.0


def check_letter_match(m):
    assert m.letter_match("cat", "cats") == 0.5
    assert m.letter_match("delivery", "delivery") == 1.0
    assert m.letter_match("a", "b") == 0.0


def check_rrf(m):
    assert m.rrf([["a", "b", "c"], ["c", "b", "d"]]) == ["c", "b", "a", "d"], "items in both lists win"
    assert m.rrf([["b"], ["a"]]) == ["a", "b"]
    assert m.rrf([]) == []
