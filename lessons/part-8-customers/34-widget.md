# Lesson 34: The chat widget

**Feature:** F8-1, F8-2 · 📐 taught from the design

## What

The **widget** is the small chat box on the *shop's own* website. The owner copies one line:

```html
<script src="https://cdn.example/agent.js" data-key="pk_x7..."></script>
```

## Why is it hard?

Our code runs inside a page that we do not own. We must not break their page, they must not break us, and **everybody can read our key**.

## Picture

<!-- viz:34 -->

```
 shop.example (customer's browser)             Kothok
 ┌───────────────────────────┐
 │ shop page                 │   1 wss://api.../?key=pk_x7
 │   <script data-key=...>   │──────────────────────────► resolve_widget(key)
 │   ┌─ shadow root ──────┐  │                            Origin == allowed domain?
 │   │ chat box           │  │   2 accepted               under the rate limit?
 │   └────────────────────┘  │◄────────────────────────── live version?
 └───────────────────────────┘   3 words...
```

## Step by step

**1. A public key is a name, not a password.** It says "I am the widget of Rima's shop". It gives access to exactly one thing: asking the live agent.

**2. Allowed domains.** The browser writes the `Origin` header itself; a web page cannot fake it. So another website cannot put Rima's bot on its page and spend her money.

But a **program** (not a browser) can write any Origin. So this check alone is not enough:

**3. Rate limits** in Redis: per connection and per widget. Count with `INCR key`. When the count is 1, start the clock with `EXPIRE key 60`. Only then: if you start it again at every question, the minute never ends and a busy visitor stays locked out. Why two limits? One person can open many connections; the widget limit stops that.

**4. Before the tenant is known.** The visitor has no login. The narrow door `resolve_widget(public_key)` gives back only the workspace and its allowed domains ([lesson 13](../part-3-backend/13-tenant-isolation.md)).

**5. Only a live version.** No published version? The box says it politely. A draft never answers customers.

**6. The connection's life.** Phones lose the network. The widget connects again after 1, 2, 4... seconds, with a little random extra time. Why random? After our server restarts, 1000 widgets would otherwise come back in the same moment.

**7. Safe text.** Answers are put in with `textContent`, never `innerHTML`. Otherwise text like `<img onerror=...>` could run code on the shop's page.

**8. Everybody can use it.** Labels for screen readers, keyboard use, `aria-live` so new answers are read aloud.

## In Kothok

Tasks F8-1, F8-2; FR-8.01 to FR-8.07 in the [SRS](../../../kothok/docs/01-requirements/srs.md); [ADR-0021](../../../kothok/docs/03-decisions/adr/0021-widget-preact-shadow-dom.md). The planned folder is `widget/`.

In mini-kothok: [widget.js](../../mini-kothok/app/static/widget.js), `widget_chat` in [main.py](../../mini-kothok/app/main.py), `too_many` in [chat.py](../../mini-kothok/app/chat.py).

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-34 -->

## Practice: mini step 8

Follow "Try the widget" in the [mini-kothok README](../../mini-kothok/README.md).

- 🟢 Open the demo website with your key and chat. Then change one letter in the key and look at the browser console.
- 🟡 Send 21 quick questions. Find the limit in the code.
- 🔴 The mini limit counts per *connection*. Reload the page: the count starts at zero again! Add a second limit per widget, for example 200 per minute. Where must you pass the key?

## Check yourself

<details><summary>Somebody copies the key from the page's HTML. What can they do?</summary>

From another website: nothing, the Origin is wrong. With their own program: ask questions, up to the rate limit. They cannot read conversations, change anything or see other shops.
</details>

## Summary

A public key names the widget. Allowed domains stop other websites, rate limits stop programs, and a narrow function finds the tenant. The widget must be a polite guest.

---

← [33 The dashboard: Next.js, bn/en, typed client](../part-8-customers/33-dashboard.md) · [Syllabus](../../SYLLABUS.md) · [35 Bundle size and Shadow DOM](../part-8-customers/35-bundle-size.md) →
