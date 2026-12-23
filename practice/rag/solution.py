"""Guide 13: is the search good? Measure it."""


def recall_at_k(found: list[str], right: set[str], k: int) -> float:
    return len(right & set(found[:k])) / len(right) if right else 0.0


def mean_reciprocal_rank(tests: list[tuple[list[str], set[str]]]) -> float:
    def one(found: list[str], right: set[str]) -> float:
        return next((1 / place for place, chunk in enumerate(found, 1) if chunk in right), 0.0)

    return sum(one(*test) for test in tests) / len(tests) if tests else 0.0


def best_minimum(tests: list[tuple[float, bool]], wrong_answer_cost: float = 5.0) -> float:
    def cost(minimum: float) -> float:
        return sum(
            wrong_answer_cost if score >= minimum and not known else 1.0 if score < minimum and known else 0.0
            for score, known in tests
        )

    return min({score for score, _ in tests}, key=lambda m: (cost(m), -m))
