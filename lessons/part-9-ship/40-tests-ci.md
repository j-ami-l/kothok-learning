# Lesson 40: Tests and CI

**Feature:** F0-3 · 🧱 the code is in Kothok today

**New to this? First read levels 1 and 2 of:** [Guide 16: Tests from zero: pytest and Vitest](../../guides/g16-testing.md)

## What

A **test** is code that checks code. **CI** (*Continuous Integration*) is a computer that runs all checks for every pull request.

## Why

You repair one thing and break another. Nobody can check 300 behaviours by hand each day. Tests can, in a minute.

## Picture

<!-- viz:40 -->

```
 few    ▲   end-to-end: browser clicks through everything     slow, breaks easily
        │   integration: API + real database                  the most valuable here
 many   ▼   unit: one function                                fast, exact

 you push ─► CI: lint ─► types ─► migrations ─► tests ─► build ─► green? ─► may merge
```

## Step by step

**1. The shape of a test:** prepare, act, check.

```python
def test_same_question_other_shop_gets_other_key():
    red = cache_key("red", 1, "charge?")       # act
    blue = cache_key("blue", 1, "charge?")
    assert red != blue                          # check
```

The name says the rule. When it fails, you know what broke before you read the code.

**2. Fakes for models.** Real models cost money and answer differently each time. The fakes always answer the same.

**3. A real database.** RLS lives *inside* PostgreSQL. A fake database would pass every isolation test and prove nothing. So CI starts a real PostgreSQL with the real role script.

**4. What CI checks in Kothok:**

| Check | Finds |
|---|---|
| ruff | Style, unused code, common mistakes |
| mypy / tsc | Wrong types |
| One Alembic head | Two migrations in parallel |
| pytest, at least 70% coverage | Broken behaviour |
| vitest, build | Broken frontend |
| API client drift | Backend changed, types did not |
| PR title | Messy history |

*Coverage* is the share of lines that tests run. 100% coverage does not mean "correct": a line can run without anyone checking the result.

**5. Test the rule, not the inside.** "Blue cannot see red's source" stays true after every rewrite. "Function X calls function Y" breaks for no reason.

**6. A bug becomes a test.** First write a test that fails because of the bug, then repair. The bug can never come back quietly. (`Dhaka baire delivery charge` is such a test.)

**7. A test must be able to fail.** Break the code on purpose. If the test stays green, it tests nothing.

## In Kothok

[backend-ci.yml](../../../kothok/.github/workflows/backend-ci.yml) · [frontend-ci.yml](../../../kothok/.github/workflows/frontend-ci.yml) · [test_rls_isolation.py](../../../kothok/backend/tests/test_rls_isolation.py) · [test_reranker.py](../../../kothok/backend/tests/test_reranker.py)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-40 -->

## Practice: mini tests

```bash
docker compose exec api python -m unittest discover -s tests
```

- 🟢 Read [test_mini.py](../../mini-kothok/tests/test_mini.py). Write the four rules in your own words.
- 🟡 Break isolation on purpose. As admin, run `docker compose exec db psql -U admin mini -c "ALTER TABLE source NO FORCE ROW LEVEL SECURITY; ALTER TABLE source DISABLE ROW LEVEL SECURITY"`. Run the tests. Which one fails? Switch it on again with `ENABLE` and `FORCE`.
- 🔴 Write a test for the rule "a changed price is not visible before publishing" ([lesson 39](../part-8-customers/39-change-monitoring.md)).

After changing a test file, rebuild with `docker compose up -d --build api`.

## Check yourself

<details><summary>All tests are green and the product is still broken. How?</summary>

Each part works alone, but they are not connected. The missing worker (PR 87) and the unused vertical rules (PR 88) were like this. At least one test must go the whole way.
</details>

## Summary

Tests protect rules, CI runs them for everyone. Use fakes for models and a real database for isolation. Make sure a test can fail.

**Go deeper, from zero:** [Guide 16: Tests from zero: pytest and Vitest](../../guides/g16-testing.md)

---

← [39 Change monitoring and retesting](../part-8-customers/39-change-monitoring.md) · [Syllabus](../../SYLLABUS.md) · [41 Security as one picture](../part-9-ship/41-security.md) →
