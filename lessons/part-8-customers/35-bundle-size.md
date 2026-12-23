# Lesson 35: Bundle size and Shadow DOM

**Feature:** F8-3 · 📐 taught from the design

## What

**Bundle size** is how much JavaScript the visitor must download. **Shadow DOM** is a wall that keeps our styles and the shop's styles apart.

## Why

The shop's visitor did not ask for our widget. On a slow phone, each extra 100 KB delays *the shop's own page*, and the owner removes our widget.

```
 At 1.6 megabit/s (a weak mobile connection):
   50 KB   ██                         0.26 s
  500 KB   ██████████████████████     2.6 s   + time to read and run the code
```

**The rule (NFR-P-08):** at most **50 KB** after gzip, before voice starts. CI measures it and fails when it is more.

## Picture: load only what is needed

<!-- viz:35-budget -->

```
 page opens      ─► agent.js, small: button + chat     (≤ 50 KB)
 click "Chat"    ─► open the WebSocket
 click "Call"    ─► import("livekit-client")           (big, only now)
```

## Step by step: size

**1. Preact instead of React.** The same way to write components. React with its DOM part is around ten times bigger.

**2. Minify.** Remove spaces, shorten names. **Gzip** then packs repeated text for the journey.

**3. Tree shaking.** The build tool drops functions nobody uses, if you import exactly: `import { x } from "lib"`.

**4. Code splitting.** `await import("./voice")` makes a second file, loaded only when this line runs. Most visitors never call, so they never pay for it.

**5. Look inside.** A *bundle analyser* draws each library as a box. Often one forgotten library is half of the size.

**6. Guard it in CI.** Size grows slowly, 2 KB at a time. Only a hard limit stops that.

## Step by step: Shadow DOM

A shop may have CSS like `button { background: red !important }`. Three ways to survive:

| Way | Good | Bad |
|---|---|---|
| Plain HTML in the page | Easy | Their CSS destroys our box, ours destroys their page |
| iframe | Strongest wall | Hard to resize, microphone permission is harder |
| **Shadow DOM** | Wall for CSS, still one page | Inherited things like font need a reset |

```js
const root = host.attachShadow({ mode: "closed" });
root.innerHTML = `<style>button { ... }</style> ...`;
```

Styles outside do not come in, and styles inside do not go out. We tested it: the demo site turns all its text and buttons red with `!important`, and our button stayed grey.

It is a wall for *styles*, not for security.

## In Kothok

Task F8-3; NFR-P-08 and NFR-P-09 in the [SRS](../../../kothok/docs/01-requirements/srs.md); [ADR-0021](../../../kothok/docs/03-decisions/adr/0021-widget-preact-shadow-dom.md).

mini-kothok's [widget.js](../../mini-kothok/app/static/widget.js) is plain JavaScript: about **1.4 KB** gzipped. It shows how small the core idea is.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-35 -->

## Practice: lab `bundle`

- 🟢 `gzip_kb` · 🟡 `download_ms` · 🔴 `first_load`

```bash
python3 practice/check.py bundle
```

- 🟡 Measure ours: `curl -s localhost:8100/widget.js | wc -c`, and then `curl -s localhost:8100/widget.js | gzip -9 | wc -c`.
- 🔴 In `demo-site/index.html`, add `* { font-size: 40px !important }`. Is our box protected? Then replace the shadow root in `widget.js` by the plain `host` element and look again. Undo both.

## Check yourself

<details><summary>Is a picture of 100 KB as bad as JavaScript of 100 KB?</summary>

No. Both must be downloaded, but JavaScript must also be read, compiled and run, and meanwhile the page can freeze.
</details>

## Summary

Send little, send late, and let CI guard the limit. Shadow DOM keeps the shop's design and ours apart.

---

← [34 The chat widget](../part-8-customers/34-widget.md) · [Syllabus](../../SYLLABUS.md) · [36 Voice: from sound to answer to sound](../part-8-customers/36-voice-pipeline.md) →
