def check_can_start(m):
    assert m.can_start(set(), m.TASKS) == ["F0-1"], "with nothing done, only F0-1 can start"
    assert m.can_start({"F0-1", "F0-2"}, m.TASKS) == ["F0-3", "F0-4", "F0-6"]


def check_build_order(m):
    order = m.build_order(m.TASKS)
    assert sorted(order) == sorted(m.TASKS), "every task must be there once"
    for task, needs in m.TASKS.items():
        for need in needs:
            assert order.index(need) < order.index(task), f"{need} must come before {task}"
    try:
        m.build_order({"a": ["b"], "b": ["a"]})
    except ValueError:
        return
    raise AssertionError("a circle must raise ValueError")


def check_longest_chain(m):
    chain = m.longest_chain({"a": [], "b": ["a"], "c": ["b"], "d": ["a"]})
    assert chain == ["a", "b", "c"], f"got {chain}"
    real = m.longest_chain(m.TASKS)
    assert all(x in m.TASKS[y] for x, y in zip(real, real[1:])), "each task must need the one before it"
    assert len(real) == 21, f"Kothok's longest chain has 21 tasks, you found {len(real)}"
