# Lesson 45: Final project

**Feature:** all · your own work

## What

You build a complete feature alone, the Kothok way: from requirement to release.

## Why

Reading gives you words. Building shows what you really understood.

## The feature: "Opening hours that know the time"

A customer asks: **"Are you open now?"** / **"এখন কি খোলা?"**

The fact says `Opening hours: 10:00-20:00`. The agent must answer yes or no from the **current time in Dhaka**, and say "not sure" if no hours are approved.

It is small, but touches every part: fact, engine, language, cache, tests, version.

## Picture

<!-- viz:45 -->

```
 "এখন কি খোলা?" ─► intent "open now?" ─► approved fact, right release ─► compare with Dhaka time
                                                 │ none                         │
                                                 ▼                              ▼
                                             "not sure"              "হ্যাঁ, রাত ৮টা পর্যন্ত খোলা"
```

## Step by step

**1. Plan** ([lesson 04](../part-1-planning/04-from-idea-to-issue.md)). Write one requirement with "shall", and three "done when" lines. Make a branch: `git switch -c feat/open-now`.

**2. Think before code.** Write down your answers:

- What does the fact look like? What if it says "10am to 8pm", or "Friday closed"? What will you support, and what becomes "not sure"?
- Dhaka time, not the server's time. How? (`zoneinfo.ZoneInfo("Asia/Dhaka")`)
- **The trap:** may this answer go into the cache? For how long?
- What happens exactly at 20:00? And with hours like `18:00-02:00`?

**3. Write tests first** ([lesson 40](../part-9-ship/40-tests-ci.md)). The time must be a *parameter* of your function. Otherwise your test passes in the morning and fails in the evening.

```python
def is_open(hours: str, now: time) -> bool | None:   # None = I can't read this
```

**4. Build it** in mini-kothok: a function in `answers.py` that runs beside `fact_lookup`.

**5. Verification** ([lesson 30](../part-7-verification/30-test-callers.md)). Add a scenario to `testing.py`. What is the expected answer, when it depends on the clock?

**6. Measure** ([lesson 26](../part-6-latency/26-measuring.md)). Did `from the cache` or `asks the model` get slower?

**7. Release.** Approve, test, publish, ask, go back to the old version, ask again.

**8. Write a debrief**: what, why, what went wrong, what you would do differently. Commit it.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-45 -->

## Done when

- [ ] Works in Bangla and English
- [ ] No approved hours: "not sure"
- [ ] Two shops with different hours never mix
- [ ] Tests exist for open, closed, the edge minute, unreadable text, over midnight
- [ ] You can say why it is or is not cached
- [ ] An old version still uses its old hours

<details><summary>Hint about the cache</summary>

"Yes, we are open" is true at 19:59 and wrong at 20:01. Our cache keeps answers for an hour. So don't cache this outcome. Cache only things that are true for the whole release.
</details>

## If you want more

1. Add **roles** to mini-kothok, so only a reviewer can approve for the bank.
2. Repair every weakness you found in [lesson 41](../part-9-ship/41-security.md).
3. Use a real embedding model instead of the toy, behind the same function. Do your cut-off numbers still fit?
4. Take a real task from Kothok, for example F3-1. Read the [task list](../../../kothok/docs/00-overview/task-list.md) and follow [CONTRIBUTING.md](../../../kothok/CONTRIBUTING.md).

## The last test

Explain these to a friend, two minutes each, without notes:

1. What happens between "customer asks" and "customer hears the first word"?
2. How do we know that the agent is right, and how does it stay right?
3. A developer forgets `WHERE workspace_id`. What happens?
4. Why is one server enough, and when is it not?

If you can do that, you do not only *use* this project. You understand it.

## Summary

A feature is more than code: a requirement, thinking about edges, tests, a measurement, a release and a debrief. You now know every step.

---

← [44 Operations: backup, load test, incidents](../part-9-ship/44-operations.md) · [Syllabus](../../SYLLABUS.md)
