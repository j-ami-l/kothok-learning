"""Lessons 36 and 37: whose turn is it to talk?"""


def end_of_turn(loud: list[bool], frame_ms: int, silence_ms: int = 300) -> int | None:
    """`loud` has one True/False per sound frame. The person is done after speaking and then
    being quiet for silence_ms. Return the time in ms when we know it, else None.

    Quiet before the first word does not count.
    """
    spoke, quiet = False, 0
    for number, is_loud in enumerate(loud, start=1):
        if is_loud:
            spoke, quiet = True, 0
        elif spoke:
            quiet += frame_ms
            if quiet >= silence_ms:
                return number * frame_ms
    return None


def speakable(tokens: list[str], ends: str = "।.?!") -> list[str]:
    """Join tokens into sentences, so TTS can start with the first one before the last is written.

    A sentence is ready when a token ends with one of `ends`. Text left at the end is one more
    sentence. Strip spaces, skip empty ones.
    """
    sentences, current = [], ""
    for token in tokens:
        current += token
        if current.rstrip().endswith(tuple(ends)):
            sentences.append(current.strip())
            current = ""
    return [*sentences, current.strip()] if current.strip() else sentences


def next_state(state: str, event: str) -> tuple[str, list[str]]:
    """Return (new state, actions). An unknown pair changes nothing and has no actions.

    listening + user_stopped  -> thinking,  ["start_answer"]
    thinking  + first_audio   -> speaking,  ["play"]
    thinking  + user_speaks   -> listening, ["cancel_answer"]
    speaking  + user_speaks   -> listening, ["stop_audio", "cancel_answer"]   (barge-in)
    speaking  + audio_done    -> listening, []
    """
    table = {
        ("listening", "user_stopped"): ("thinking", ["start_answer"]),
        ("thinking", "first_audio"): ("speaking", ["play"]),
        ("thinking", "user_speaks"): ("listening", ["cancel_answer"]),
        ("speaking", "user_speaks"): ("listening", ["stop_audio", "cancel_answer"]),
        ("speaking", "audio_done"): ("listening", []),
    }
    return table.get((state, event), (state, []))
