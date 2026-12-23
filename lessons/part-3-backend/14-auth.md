# Lesson 14: Sign-in, sessions, CSRF, roles

**Feature:** F1 · 🧱 the code is in Kothok today

**New to this? First read levels 1 and 2 of:** [Guide 3: FastAPI the way Kothok uses it](../../guides/g03-fastapi-in-kothok.md)

## What

Two different questions:

- **Authentication**: *who are you?* (Google sign-in, session)
- **Authorization**: *may you do this?* (roles)

## Why

Kothok stores no passwords. What we do not have cannot be stolen. Google already does passwords, phones and suspicious logins well ([ADR-0018](../../../kothok/docs/03-decisions/adr/0018-google-oauth-own-session.md)).

## Picture

<!-- viz:14 -->

```
 Browser                Kothok API                       Google
   │── "sign in" ────────►│                                │
   │◄── go to Google ─────│  + signed "state" cookie       │
   │──────────────────── log in there ────────────────────►│
   │◄──────────── back to Kothok with a one-time code ─────│
   │── code + state ─────►│── code + our secret ──────────►│
   │                      │◄── name, email ────────────────│
   │◄── session cookie ───│  saves only HASH(token)        │
```

This is called **OAuth**. Google tells us who the person is. We never see the password.

## Step by step

**1. State.** A random value we give at the start and check at the end. Without it, an attacker could finish *their* login in *your* browser.

**2. Session token.** After login we make a long random text. The browser keeps it in a cookie. The database keeps only its **SHA-256 hash**, valid for 7 days.

*A hash is a one-way fingerprint: easy to make, impossible to turn back.* If someone steals the database, the hashes are useless for login.

**3. Cookie flags:**

| Flag | Protects from |
|---|---|
| `HttpOnly` | JavaScript cannot read it, so a script attack cannot steal it |
| `Secure` | Sent only over HTTPS |
| `SameSite=Lax` | Not sent with POST requests from other websites |

**4. CSRF.** Your browser sends cookies by itself. An evil page could try to send "delete" *with your cookie*. So changing requests must also carry a header:

```
 cookie  kothok_csrf = abc     (sent by the browser itself)
 header  X-CSRF-Token: abc     (only OUR page can read the cookie and copy it)
 equal? ─► allowed
```

**5. Roles.**

| Role | Can |
|---|---|
| Owner | Everything, members too |
| Staff | Sources, conversations, handoffs |
| Reviewer | Approve facts and bank / Islamic versions |

`require_role("owner")` runs on **every** request. Hiding a button in the browser is comfort, not security.

**6. Development login.** A shortcut without Google for laptops and tests. It is switched off when `APP_ENV=production`.

## Why not JWT?

A JWT is a signed ticket that the server does not store. It is quick, but you cannot cancel it: after "sign out" it still works until it ends. Our session row can be deleted, so sign-out is immediate. The cost is one small database read.

## In Kothok

[oauth.py](../../../kothok/backend/app/modules/auth/oauth.py) · [service.py](../../../kothok/backend/app/modules/auth/service.py): `hash_token`, `verify_csrf`, `require_role` · [test_google_oauth_and_csrf.py](../../../kothok/backend/tests/test_google_oauth_and_csrf.py)

mini-kothok uses a **signed cookie** instead ([security.py](../../mini-kothok/app/security.py)): `workspace.signature`. Change one letter and the signature is wrong.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-14 -->

## Practice: lab `auth`

- 🟢 `token_to_store` · 🟡 `read_signed` · 🔴 `allow` (session, CSRF and role together)

```bash
python3 practice/check.py auth
```

Then attack mini-kothok: log in as red-shop, open the browser's cookie page (F12 → Application → Cookies), and change a letter. What does the page say?

## Check yourself

<details><summary>Why use `hmac.compare_digest` and not `==`?</summary>

`==` stops at the first different letter. The tiny time difference can tell an attacker how many letters were right.
</details>
<details><summary>401 or 403 for a wrong CSRF token?</summary>

It is 403. We know who you are, but this request is not trusted.
</details>

## Summary

Google proves who you are. We keep a hashed, cancellable session in a protected cookie. Changing requests need a second proof (CSRF), and the server checks the role every time.

**Go deeper, from zero:** [Guide 3: FastAPI the way Kothok uses it](../../guides/g03-fastapi-in-kothok.md)

---

← [13 Tenant isolation with RLS](../part-3-backend/13-tenant-isolation.md) · [Syllabus](../../SYLLABUS.md) · [15 Uploads and file storage](../part-4-knowledge/15-uploads-storage.md) →
