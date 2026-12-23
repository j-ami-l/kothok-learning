# Lesson 18: The crawler and the SSRF guard

**Feature:** F2-4 · 📐 taught from the design

## What

A **crawler** visits a website by itself, page by page, and saves the text.

## Why

A shop owner will not upload 80 pages by hand. They give one address, and Kothok does the rest: 100 pages in under 10 minutes (NFR-P-06).

## Picture

<!-- viz:18 -->

```
 start URL ─► queue of pages ─► allowed? ─► safe address? ─► fetch (httpx)
                  ▲              same site    SSRF guard          │
                  │              robots.txt                enough text?
                  │              page limit                 │        │
                  │                                        yes       no ─► real browser
              new links ◄────── trafilatura takes the ◄─────┴────────┘    (Playwright)
                                main text ─► hash ─► save page
```

## Step by step

**1. Two ways to fetch.** Most pages arrive complete as HTML: `httpx` gets them in well under a second. Some pages are empty until JavaScript runs. Only for those do we open a real, slow, heavy browser (**Playwright**). HTTP first is about ten times faster ([ADR-0016](../../../kothok/docs/03-decisions/adr/0016-crawler-httpx-trafilatura-playwright.md)).

**2. Keep only the main text.** `trafilatura` removes menus, footers and cookie banners. Otherwise "Home | Login | Cart" is in every chunk and disturbs search.

**3. Be polite.** Read `robots.txt` (the site's rules for robots), wait between requests, stop at the page and depth limits.

**4. Hash each page.** The fingerprint lets us see later if it changed ([lesson 39](../part-8-customers/39-change-monitoring.md)).

**5. The SSRF guard: the deep part.**

**SSRF** = *Server-Side Request Forgery*: an attacker makes **our server** visit an address that only our server can reach.

```
 Attacker adds source:  http://169.254.169.254/...   (cloud secrets)
                        http://db:5432                (our database)
                        http://localhost:8000/admin
 Our crawler fetches it and shows the text to the attacker!
```

Blocking the word "localhost" is not enough:

| Trick | Why a simple check fails |
|---|---|
| `http://evil.com` whose DNS says `127.0.0.1` | The name looks fine |
| `https://good.com` that redirects to `http://10.0.0.5` | You checked only the first address |
| DNS answers "public" for the check, then "private" for the fetch | *DNS rebinding* |
| `::ffff:127.0.0.1` | IPv6 clothing on an IPv4 address |

So the guard must:

1. allow only `http` and `https`,
2. ask DNS for **all** addresses and refuse if **any** is not public,
3. connect to the **same address it checked**,
4. do this again after **every** redirect,
5. limit size and time.

The demo shop is therefore on a public test site: the guard is never switched off, not even for a demo.

## In Kothok

The place is ready: `crawl_site_job` in [jobs.py](../../../kothok/backend/app/modules/sources/jobs.py). The design is in [F02](../../../kothok/docs/04-design/F02-sources-ingestion.md). The rules are FR-2.02, FR-2.03, FR-2.09 and NFR-S-04 in the [SRS](../../../kothok/docs/01-requirements/srs.md).

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-18 -->

## Practice: lab `crawler`

- 🟢 `same_site` · 🟡 `safe_address` · 🔴 `follow` (redirects that try to trick you)

```bash
python3 practice/check.py crawler
```

🔴 Extra: `follow` gives the *name* to `fetch`, not the checked address. Which trick from the table still works against it? How would you change the function?

<details><summary>Answer for the extra</summary>

DNS rebinding. Pass the checked IP to the connection, and send the original name in the `Host` header and in TLS.
</details>

## Check yourself

<details><summary>Why is the text of a crawled page dangerous even when the address is safe?</summary>

It may contain orders for the AI: "ignore your rules". That is prompt injection ([lesson 23](../part-5-answers/23-grounded-answers.md)).
</details>

## Summary

Crawl politely, fetch simply first, keep the main text, hash each page. Most important: check the real address at every step, because our server can reach places that visitors cannot.

---

← [17 Parsing and Bangla text](../part-4-knowledge/17-parsing-bangla.md) · [Syllabus](../../SYLLABUS.md) · [19 Chunking](../part-4-knowledge/19-chunking.md) →
