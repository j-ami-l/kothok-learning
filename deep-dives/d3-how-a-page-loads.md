# Deep dive 3: How a web page loads

**Kind:** sizes measured on Kothok's real dashboard build, 2026-12-23

## What

You type an address. A second later you see a page and can click. In between, the browser does about eight things in a fixed order.

## Why

If you know the order, you know what to make faster. A smaller picture does not help when everybody waits for JavaScript.

## Picture

<!-- viz:d3-waterfall -->

Choose a slower connection and see which bar grows most.

## Step by step

**1. DNS.** The name `app.example` becomes a number (IP address), like a phone book.

**2. TCP and TLS.** Hello, and a secret language. Two round trips or more. On a slow phone network one round trip can be 150 ms or longer.

**3. HTML arrives.** Kothok's pages are made **before** anybody asks (static pages, `●` in the build output). So the server only hands out a finished file.

**4. CSS.** The browser shows nothing until it has the styles. This is called **render-blocking**. Kothok has about 5 KB of CSS (gzip), so it hurts very little.

**5. First paint.** Now you *see* the page. This moment has a name: **FCP**, First Contentful Paint.

**6. JavaScript downloads.** For the Sources page: 136 KB.

**7. JavaScript runs.** Unpacking, reading, running. On a cheap phone this can take longer than the download.

**8. Hydration.** React walks over the finished HTML and connects the buttons. Before this, a button is only a picture of a button.

**9. Data.** Now the page asks the API, `GET /api/v1/sources`. This is one more round trip.

```
 see it (HTML + CSS)  ───►  use it (JavaScript)  ───►  real data (API)
```

## Three tricks Kothok uses

| Trick | What it does | Where |
|---|---|---|
| Static pages | HTML is ready before you ask | `generateStaticParams` for `bn` and `en` |
| Cut fonts | 80 font files exist, but the browser takes only the letters it needs (`unicode-range`) | `@fontsource` packages |
| One file per page | You don't download the Agent page when you open Sources | [Deep dive 4](d4-how-bundling-works.md) |

## Second visit

The files have a fingerprint in the name: `105-1e748cd05af6f50f.js`. When the content changes, the name changes. So the browser may keep a file **forever** and still never show an old one. The second visit downloads almost no JavaScript.

## In Kothok

- Languages and layout: [layout.tsx](../../kothok/frontend/src/app/[locale]/layout.tsx)
- The page that asks the API: [SourcesManager.tsx](../../kothok/frontend/src/components/SourcesManager.tsx)
- Build settings: [next.config.ts](../../kothok/frontend/next.config.ts)

**Remember:** `make up` runs the *developer* version. It builds each page when you open it and holds a lot of memory (we saw 3.2 GB). Never measure speed there. The finished build is a different program.

## Practice

- 🟢 Open any website, press F12, choose **Network**, reload. Find the first file and the biggest file.
- 🟡 In the same place choose **Slow 4G** and reload. When do you see something? When can you click?
- 🔴 In the picture above: at "Slow phone", what helps more, half the JavaScript or no TLS trip? Guess first, then count.

## Check yourself

<details><summary>The page is visible, but a click does nothing. Why?</summary>

JavaScript is still downloading, or hydration is not finished.
</details>

<details><summary>Why may a browser keep the JavaScript files forever?</summary>

The name contains a fingerprint of the content. New content has a new name.
</details>

## Summary

First you see (HTML and CSS), then you can click (JavaScript), then you get your data (API). On slow phones the round trips and the JavaScript are the big blocks.
