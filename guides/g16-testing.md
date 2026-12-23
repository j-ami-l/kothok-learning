# Guide 16: Tests from zero: pytest and Vitest

**For:** you can write a function · **Practice:** the FastAPI experiment, mini-kothok

## What

A **test** is a small program that uses your program and checks the result. **pytest** runs the Python tests, **Vitest** the frontend tests.

## Why

You repair one thing and break another. Nobody can check 250 things by hand after each change. Kothok's tests do it in a short time: 213 in the backend and 41 in the frontend on 2026-12-23. And a test is honest documentation: it shows how the code is meant to be used.

## Picture

```
              ▲ few     whole product, real browser       slow, finds everything
             ╱ ╲
            ╱   ╲       API with real database            middle: roles, RLS, SQL
           ╱     ╲
          ╱───────╲     single functions                  very quick, very many
```

## Level 1: zero

**1. The smallest test.**

```python
def test_total():
    assert total(price=60, count=2) == 120
```

pytest finds every function that begins with `test_`. `assert` means: this must be true.

**2. Three steps in every test.** Prepare, do, check:

```python
async def test_health_ok():
    app = create_app(Settings(app_env="ci", session_secret="test-secret"))     # prepare
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/health")                                      # do
    assert resp.status_code == 200                                              # check
```

`ASGITransport` calls the app directly, without a network and without Uvicorn. This works because an ASGI app is only a function ([guide 4](g04-fastapi-speed.md)).

**3. First red, then green.** Let the test fail once. A test that has never failed may be checking nothing.

## Level 2: medium

**4. Fixtures prepare things.** A test asks for them by name, like a dependency in FastAPI:

```python
@pytest.fixture
def owner():
    return {"x-token": "red-owner"}

def test_list(owner): ...
```

With `yield` a fixture also cleans up afterwards.

**5. One test, many cases.**

```python
@pytest.mark.parametrize("text, kind", [("menu.pdf", "pdf"), ("virus.exe", None), ("noname", None)])
def test_kind(text, kind):
    assert detect(text) == kind
```

**6. Fakes instead of real things.** `FakeLLM` always gives the same words, costs nothing and works without internet. `FakeQueue` writes jobs into a list, and can fail on command: `queue.fail = True`. So you can also test the **bad** days.

**7. What should be fake?**

| Real | Fake |
|---|---|
| PostgreSQL: RLS, constraints and SQL are the point | AI models: slow, expensive, different each time |
| Our own code | Google, S3, e-mail |

If you replace the database with a fake, your isolation test proves nothing.

## Level 3: deep

**8. Test what must never happen.** The most valuable tests in Kothok are: another shop's row is **not** visible, a reviewer may **not** delete, a wrong origin does **not** get a chat. Good news is easy. Test the "no".

**9. A test that cannot run must shout.** Without a test database, Kothok's test is skipped on a laptop. But in CI it **fails**: [conftest.py](../../kothok/backend/tests/conftest.py). Otherwise the isolation tests could be skipped for months, with a green sign.

**10. Shaky tests.** A test that sometimes fails is worse than none: people stop believing. Usual reasons: `sleep(0.1)` instead of waiting for a sign, the real time, a fixed order without `ORDER BY`, leftovers from another test. Repair the reason. Do not simply run it again.

**11. Coverage is a map, not a mark.** `--cov` shows lines that no test touched. 100% does not mean right: a line can run without anybody checking its result.

**12. Testing a component.** [SourcesManager.test.tsx](../../kothok/frontend/src/components/SourcesManager.test.tsx) replaces the API client, draws the component in a pretend browser (`jsdom`), and searches like a person: by label and by button name.

```tsx
fireEvent.click(screen.getByRole("button", { name: t.note.submit }));
```

Searching by role has a gift: if the test finds the button, a screen reader finds it too.

**13. Testing an AI.** The words change each time. So check facts, not sentences ("contains 60"), use many scenarios, and count the results. That is a whole part of Kothok: [part 7](../lessons/part-7-verification/30-test-callers.md).

**14. Break it on purpose.** Remove the role check from a route and run the tests. Do they become red? If not, a test is missing. This is called *mutation testing*, and you can do it by hand in one minute.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g16 -->

## Practice

- 🟢 Run the tests of the FastAPI experiment, while it is running:

```bash
docker exec lab-api python -m unittest -v test_main
```

- 🟡 In `experiments/fastapi/main.py`, change `require_role("owner")` to `current_user`. Which test becomes red? Undo it.
- 🔴 Write a test for a bug that does not exist yet: a title of only spaces. What should happen? Make the test red first, then the code right.

## Check yourself

<details><summary>All tests are green. Is the program free of bugs?</summary>

No. The things you thought of work. A bug that a customer finds becomes a new test, before you repair it.
</details>
<details><summary>Why does CI use a real PostgreSQL?</summary>

Row-Level Security, constraints and the search SQL exist only there. A fake would say yes to everything.
</details>

## Summary

Prepare, do, check. Many small tests, some with the real database, few with the whole product. Use fakes for the outside world, and test above all what must never happen.
