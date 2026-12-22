"""Lessons 30 and 31: simulated callers and fair marks."""

import re


def make_scenarios(facts: dict[str, str], missing: list[str]) -> list[dict[str, str]]:
    """One {"kind": "known", "ask": name, "expect": value} per fact, then
    one {"kind": "missing", "ask": name, "expect": "not_sure"} per missing fact.
    """
    raise NotImplementedError


def invented_numbers(reply: str, evidence: str) -> list[str]:
    """Return the numbers in the reply that are not in the evidence, in order.

    A fixed check like this is free, fast, and never in a different mood.
    Whole numbers only: "60" is not supported by "160".
    """
    raise NotImplementedError


def grade(scenario: dict[str, str], outcome: str, reply: str, evidence: str, judge) -> tuple[bool, str]:
    """Return (passed, reason). Fixed checks first; ask the judge only if they all pass.

    1. A "missing" scenario passes only if outcome is "not_sure": (True, "ok") or (False, "invented answer").
    2. Numbers without evidence: (False, "invented number").
    3. The expected value is not in the reply: (False, "wrong value").
    4. judge(reply) is a slow, paid model call that returns True or False: (True, "ok") or (False, "judge said no").
    """
    raise NotImplementedError
