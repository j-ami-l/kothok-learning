"""Lesson 23: give the model evidence, and never let evidence give orders."""

import html

NOT_SURE = "I am not sure about that."


def wrap_context(chunks: list[str]) -> str:
    """Return `<context>`, one line per chunk, `</context>`, joined by new lines.

    Escape every chunk with html.escape, so a page cannot write its own </context>.
    """
    return "\n".join(["<context>", *(html.escape(chunk) for chunk in chunks), "</context>"])


def build_messages(rules: str, chunks: list[str], question: str) -> list[dict[str, str]]:
    """Return [system message, user message], each {"role": ..., "content": ...}.

    Rules go in "system". The context, then an empty line, then the question go in "user".
    """
    return [
        {"role": "system", "content": rules},
        {"role": "user", "content": f"{wrap_context(chunks)}\n\n{question}"},
    ]


def choose_reply(found: list[tuple[str, float]], cutoff: float) -> str | list[str]:
    """`found` is (chunk, score). Return the chunks with score >= cutoff, best first.

    If none is good enough return NOT_SURE. The model is then never called.
    """
    good = sorted((f for f in found if f[1] >= cutoff), key=lambda f: -f[1])
    return [chunk for chunk, _ in good] or NOT_SURE
