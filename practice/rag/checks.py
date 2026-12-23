def check_recall_at_k(m):
    assert m.recall_at_k(["a", "x", "b", "c"], {"a", "b"}, 2) == 0.5
    assert m.recall_at_k(["a", "x", "b", "c"], {"a", "b"}, 3) == 1.0
    assert m.recall_at_k([], {"a"}, 8) == 0.0


def check_mean_reciprocal_rank(m):
    tests = [(["a", "b"], {"a"}), (["x", "b"], {"b"}), (["x", "y"], {"z"})]
    assert abs(m.mean_reciprocal_rank(tests) - 0.5) < 1e-9, "places 1, 2 and never: (1 + 0.5 + 0) / 3"


def check_best_minimum(m):
    tests = [(0.9, True), (0.8, True), (0.55, True), (0.6, False), (0.2, False)]
    assert m.best_minimum(tests) == 0.8, "one extra 'not sure' is cheaper than one wrong answer"
    assert m.best_minimum(tests, wrong_answer_cost=0.1) == 0.55
    assert m.best_minimum([(0.9, True), (0.7, True), (0.3, False)]) == 0.7
