# Guide 14: TypeScript and React from zero

**For:** you know a little HTML · **Practice:** the state experiment, Kothok's dashboard

## What

**React** builds a page from small pieces called *components*. **TypeScript** is JavaScript with types. Kothok's dashboard uses both.

## Why

Without React you write every change by hand: find this line, change its text, remove that button. With ten things that can change, you will forget one. With React you describe **how the page looks for a given state**, and React changes the page.

## Picture

<!-- viz:g14-state -->

## Level 1: zero

**First, six pieces of JavaScript.** You will see them in every React file. If you know Python, the right side helps:

| JavaScript | Meaning | In Python |
|---|---|---|
| `const x = 5` | A name that is not given a new value | `x = 5` |
| `(s) => s.id` | A small function without a name | `lambda s: s.id` |
| `const { title } = source` | Take `title` out of an object | `title = source["title"]` |
| `const [a, b] = pair` | Take the first and the second thing | `a, b = pair` |
| `[...list, x]` | A **new** list: everything from the old one, then `x` | `[*list, x]` |
| `list.map((s) => s.id)` | Do something with each thing, get a new list | `[s.id for s in list]` |

**1. A component is a function that returns HTML-like text (JSX).**

```tsx
function SourceRow({ title, status }: { title: string; status: string }) {
  return <li>{title} <b>{status}</b></li>;
}

<SourceRow title="Menu" status="done" />
```

`title` and `status` are **props**: values from outside, like arguments. `{...}` puts a JavaScript value into the page.

**2. State is the component's memory.**

```tsx
const [sources, setSources] = useState<SourceRead[]>([]);
```

`sources` is the value now. `setSources(newList)` changes it, and React draws the component again. **Never** change it directly: after `sources.push(x)` React does not notice anything.

**3. Lists need a key.** `sources.map((s) => <SourceRow key={s.id} {...s} />)`. The key tells React which row is which when the list changes. Use the id, not the place in the list.

## Level 2: medium

**4. TypeScript catches mistakes before running.**

```ts
type LoadState = "loading" | "ready" | "failed";
let state: LoadState = "redy";      // red line in the editor: a typing mistake
```

A type like `{ type: "delta"; text: string } | { type: "error"; code: string }` is a *union*. After `if (message.type === "delta")` TypeScript knows that `text` exists. Kothok's chat messages work like this: [chatSocket.ts](../../kothok/frontend/src/api/chatSocket.ts).

**5. Effects talk to the outside world.** Loading data, timers and sockets are not drawing. They belong in `useEffect`:

```tsx
useEffect(() => {
  const timer = setTimeout(refresh, 3000);
  return () => clearTimeout(timer);        // clean up when the component leaves
}, [refresh]);                             // run again only when this changes
```

If you forget the cleaning up, the timer keeps running on another page. If you forget the list at the end, the effect runs after **every** drawing.

**6. All states of a page.** A beginner draws only "ready". A real page also has *loading*, *failed*, *empty* and *not signed in*. [SourcesManager.tsx](../../kothok/frontend/src/components/SourcesManager.tsx) has a type `LoadState` for exactly this.

**7. State goes down, events go up.** The parent holds the list and gives a function `onAdded` to the form. The form calls it. So there is one truth, and not two lists that differ.

## Level 3: deep

**8. What "draw again" means.** React calls your function and gets a new description. It compares it with the old one and changes only the differences in the real page. So calling a component often is usually cheap. Slow are big calculations inside it, and very long lists.

**9. The slow old answer.** You ask for the list. The answer is slow. Meanwhile you delete a source and ask again. The new answer comes first, then the **old** one, and the deleted source is back! Kothok's repair is a counter:

```tsx
const version = ++listVersion.current;
const { data } = await apiClient.GET("/api/v1/sources");
if (data && version === listVersion.current) setSources(data.items);
```

Only the newest question may change the list. `useRef` is a memory that does **not** draw again when it changes.

**10. Asking again and again, but politely.** While a file is being read, the page asks every 3 seconds. It waits for the answer **before** it starts the next timer, so slow answers never pile up. When nothing is in work, it stops.

**11. Use the old value safely.** `setSources((prev) => [source, ...prev])` gets the newest state. `setSources([source, ...sources])` uses the list from the moment of drawing, which may be old.

**12. `useMemo` and `useCallback`** keep a value or a function between drawings. Kothok uses `useCallback` for `refresh`, because an effect depends on it. Do not put them everywhere: they cost reading time and rarely help. Measure first, with the React DevTools.

**13. When is a library worth it?** Loading, error, retry, old answers: you write this on every page. *TanStack Query* does it for you. It is in Kothok's plan, and not yet installed. For three pages your own code is fine; for thirty it is not.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g14 -->

## Practice

- 🟢 See state with your own eyes. [This small page](../experiments/react/index.html) has the idea of `useState` in 20 lines, without React. Press **Wrong** twice, then **Right** once. How often was it drawn, and why do three new lines appear at once?

```bash
xdg-open experiments/react/index.html
```

- 🟢 Open [SourcesManager.tsx](../../kothok/frontend/src/components/SourcesManager.tsx). Find every `useState` and say in one sentence what each remembers.
- 🟡 In `STATUS_STYLES`, what happens if the backend adds the status `"paused"`? Who tells you, and when?
- 🔴 On paper: a search field that asks the API while you type. Which two problems from this guide appear, and how do you solve them?

## Check yourself

<details><summary>You wrote sources.push(x) and the page did not change. Why?</summary>

React compares the old and the new value. It is the same list object, so nothing seems different. Make a new list.
</details>
<details><summary>Why does the timer effect return a function?</summary>

React calls it when the component leaves or before the effect runs again. Without it, old timers keep working.
</details>

## Summary

Describe the page for each state, and change only the state. Effects are for the outside world, and they clean up. Think of loading, errors and old answers from the start.
