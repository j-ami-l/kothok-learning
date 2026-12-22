def check_percentile(m):
    times = [30, 10, 20, 50, 40]
    assert m.percentile(times, 50) == 30 and m.percentile(times, 95) == 50
    assert m.percentile(list(range(1, 101)), 95) == 95
    assert m.percentile([7], 50) == 7


def check_total_time(m):
    assert m.total_time([300, [40, 90], 10]) == 400
    assert m.total_time([300, 250, [20, 60], 120, 400, 200, 80]) == 1410


def check_over_budget(m):
    measured = {"stt": 250, "llm": 700, "tts": 230, "logging": 90}
    assert m.over_budget(measured, {"stt": 250, "llm": 400, "tts": 200}) == [("llm", 300), ("logging", 90), ("tts", 30)]
