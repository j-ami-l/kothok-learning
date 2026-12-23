"""Guide 13: is the search good? Measure it."""


def recall_at_k(found: list[str], right: set[str], k: int) -> float:
    """Which part of the right chunks is among the first k found ones? 0.0 to 1.0."""
    raise NotImplementedError


def mean_reciprocal_rank(tests: list[tuple[list[str], set[str]]]) -> float:
    """For each (found, right): 1 / place of the first right chunk, or 0. Return the average."""
    raise NotImplementedError


def best_minimum(tests: list[tuple[float, bool]], wrong_answer_cost: float = 5.0) -> float:
    """Choose the minimum similarity for answering. Below it, the agent says "not sure".

    Each test is (similarity of the best chunk, does the knowledge really have the answer?).
    Answering without knowledge costs `wrong_answer_cost`. "Not sure" although we know costs 1.
    Try every similarity in the tests as the minimum. Equal cost: choose the higher (safer) one.
    """
    raise NotImplementedError
