def check_end_of_turn(m):
    talk, quiet = [True], [False]
    assert m.end_of_turn(quiet * 10 + talk * 5 + quiet * 6, 50) == 1050
    assert m.end_of_turn(talk * 5 + quiet * 3 + talk * 2 + quiet * 6, 50) == 800, "a short pause is not the end"
    assert m.end_of_turn(quiet * 50, 50) is None


def check_speakable(m):
    assert m.speakable(["চার্জ ", "৬০ ", "টাকা।", " আর ", "কিছু?"]) == ["চার্জ ৬০ টাকা।", "আর কিছু?"]
    assert m.speakable(["Yes. ", "One moment"]) == ["Yes.", "One moment"]
    assert m.speakable([]) == []


def check_next_state(m):
    state, log = "listening", []
    for event in ("user_stopped", "first_audio", "user_speaks", "first_audio", "user_stopped"):
        state, actions = m.next_state(state, event)
        log += actions
    assert state == "thinking"
    assert log == ["start_answer", "play", "stop_audio", "cancel_answer", "start_answer"]
