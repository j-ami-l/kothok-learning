# গাইড 16: শূন্য থেকে test: pytest আর Vitest

**কার জন্য:** আপনি function লিখতে পারেন · **অনুশীলন:** FastAPI-র experiment, mini-kothok

## কী

**Test** হলো ছোট একটা প্রোগ্রাম, যা আপনার প্রোগ্রাম ব্যবহার করে ফল যাচাই করে। Python-এর test চালায় **pytest**, frontend-এর test **Vitest**।

## কেন

একটা জিনিস ঠিক করলেন, আরেকটা ভাঙল। প্রতিটা বদলের পরে 250টা জিনিস হাতে দেখা কারও পক্ষে সম্ভব নয়। Kothok-এর test অল্প সময়ে সেটা করে: 2026-12-23-এ backend-এ 213টা আর frontend-এ 41টা। আর test সৎ একটা দলিল: কোডটা কীভাবে ব্যবহার করার কথা সেটা দেখায়।

## ছবি

```
              ▲ few     whole product, real browser       slow, finds everything
             ╱ ╲
            ╱   ╲       API with real database            middle: roles, RLS, SQL
           ╱     ╲
          ╱───────╲     single functions                  very quick, very many
```

## ধাপ 1: শূন্য

**1. সবচেয়ে ছোট test।**

```python
def test_total():
    assert total(price=60, count=2) == 120
```

`test_` দিয়ে শুরু প্রতিটা function pytest খুঁজে নেয়। `assert` মানে: এটা সত্যি হতেই হবে।

**2. প্রতিটা test-এ তিন ধাপ।** তৈরি করো, করো, যাচাই করো:

```python
async def test_health_ok():
    app = create_app(Settings(app_env="ci", session_secret="test-secret"))     # prepare
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/health")                                      # do
    assert resp.status_code == 200                                              # check
```

`ASGITransport` সরাসরি app-কে ডাকে, network আর Uvicorn ছাড়া। এটা সম্ভব, কারণ ASGI app শুধু একটা function ([গাইড 4](g04-fastapi-speed.md))।

**3. আগে লাল, তারপর সবুজ।** Test-কে একবার ব্যর্থ হতে দিন। যে test কখনো ব্যর্থ হয়নি, সে হয়তো কিছুই যাচাই করছে না।

## ধাপ 2: মাঝারি

**4. Fixture জিনিস তৈরি রাখে।** Test নাম ধরে চায়, FastAPI-র dependency-র মতো:

```python
@pytest.fixture
def owner():
    return {"x-token": "red-owner"}

def test_list(owner): ...
```

`yield` থাকলে fixture পরে পরিষ্কারও করে।

**5. এক test, অনেক অবস্থা।**

```python
@pytest.mark.parametrize("text, kind", [("menu.pdf", "pdf"), ("virus.exe", None), ("noname", None)])
def test_kind(text, kind):
    assert detect(text) == kind
```

**6. আসল জিনিসের বদলে নকল।** `FakeLLM` সবসময় একই শব্দ দেয়, দাম নেই, internet লাগে না। `FakeQueue` job লেখে একটা তালিকায়, আর বললে ব্যর্থ হয়: `queue.fail = True`। তাই **খারাপ** দিনও test করা যায়।

**7. কোনটা নকল হবে?**

| আসল | নকল |
|---|---|
| PostgreSQL: RLS, constraint আর SQL-ই তো আসল কথা | AI মডেল: ধীর, দামি, প্রতিবার আলাদা |
| আমাদের নিজের কোড | Google, S3, e-mail |

Database নকল করলে আপনার isolation test কিছুই প্রমাণ করে না।

## ধাপ 3: গভীর

**8. যা কখনো ঘটা চলবে না, সেটা test করুন।** Kothok-এর সবচেয়ে দামি test: অন্য দোকানের সারি দেখা যায় **না**, reviewer মুছতে পারে **না**, ভুল origin chat পায় **না**। ভালো খবর সহজ। "না"-টা test করুন।

**9. যে test চলতে পারে না, তাকে চেঁচাতে হবে।** Test-এর database না থাকলে Kothok-এর test ল্যাপটপে বাদ যায়। কিন্তু CI-তে সেটা **ব্যর্থ হয়**: [conftest.py](../../../kothok/backend/tests/conftest.py)। নইলে isolation test মাসের পর মাস বাদ যেত, আর চিহ্ন থাকত সবুজ।

**10. নড়বড়ে test।** যে test মাঝে মাঝে ব্যর্থ হয়, সেটা না থাকার চেয়ে খারাপ: মানুষ বিশ্বাস করা ছেড়ে দেয়। সাধারণ কারণ: সংকেতের অপেক্ষা না করে `sleep(0.1)`, আসল সময়, `ORDER BY` ছাড়া বাঁধা ক্রম, অন্য test-এর ফেলে যাওয়া জিনিস। কারণটা ঠিক করুন। শুধু আবার চালাবেন না।

**11. Coverage মানচিত্র, নম্বর নয়।** `--cov` দেখায় কোন লাইনে কোনো test যায়নি। 100% মানে ঠিক নয়: ফল কেউ যাচাই না করেও একটা লাইন চলতে পারে।

**12. Component test করা।** [SourcesManager.test.tsx](../../../kothok/frontend/src/components/SourcesManager.test.tsx) API client বদলে নকল দেয়, নকল একটা ব্রাউজারে (`jsdom`) component আঁকে, আর মানুষের মতো খোঁজে: label আর বোতামের নাম ধরে।

```tsx
fireEvent.click(screen.getByRole("button", { name: t.note.submit }));
```

Role ধরে খোঁজার একটা উপহার আছে: test যদি বোতামটা পায়, screen reader-ও পাবে।

**13. AI test করা।** শব্দ প্রতিবার বদলায়। তাই বাক্য নয়, তথ্য যাচাই করুন ("60 আছে"), অনেক scenario নিন, আর ফল গুনুন। Kothok-এর পুরো একটা অংশ এটা নিয়ে: [অংশ 7](../lessons/part-7-verification/30-test-callers.md)।

**14. ইচ্ছা করে ভাঙুন।** একটা route থেকে ভূমিকা যাচাই সরিয়ে test চালান। লাল হয়? না হলে একটা test বাদ আছে। এর নাম *mutation testing*, আর হাতে করতে এক মিনিট লাগে।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-g16 -->

## অনুশীলন

- 🟢 FastAPI-র experiment চলার সময় তার test চালান:

```bash
docker exec lab-api python -m unittest -v test_main
```

- 🟡 `experiments/fastapi/main.py`-তে `require_role("owner")` বদলে `current_user` করুন। কোন test লাল হয়? আবার আগের মতো করুন।
- 🔴 এখনও ঘটেনি এমন একটা bug-এর test লিখুন: শুধু ফাঁকা অক্ষরের title। কী হওয়া উচিত? আগে test লাল করুন, তারপর কোড ঠিক করুন।

## নিজেকে যাচাই করুন

<details><summary>সব test সবুজ। প্রোগ্রামে কি কোনো bug নেই?</summary>

তা নয়। আপনি যা ভেবেছেন সেগুলো চলে। কাস্টমার যে bug পায়, ঠিক করার আগে সেটা নতুন একটা test হয়।
</details>
<details><summary>CI আসল PostgreSQL ব্যবহার করে কেন?</summary>

Row-Level Security, constraint আর search-এর SQL শুধু সেখানেই আছে। নকল সবকিছুতেই হ্যাঁ বলত।
</details>

## সারাংশ

তৈরি করো, করো, যাচাই করো। ছোট test অনেক, আসল database দিয়ে কিছু, পুরো product দিয়ে অল্প। বাইরের জগতের জন্য নকল নিন, আর সবার আগে test করুন যা কখনো ঘটা চলবে না।
