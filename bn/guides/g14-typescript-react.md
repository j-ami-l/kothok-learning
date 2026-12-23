# গাইড 14: শূন্য থেকে TypeScript আর React

**কার জন্য:** আপনি একটু HTML জানেন · **অনুশীলন:** state-এর experiment, Kothok-এর dashboard

## কী

**React** ছোট ছোট অংশ দিয়ে পাতা বানায়, যাদের নাম *component*। **TypeScript** হলো type সহ JavaScript। Kothok-এর dashboard দুটোই ব্যবহার করে।

## কেন

React ছাড়া প্রতিটা বদল হাতে লিখতে হয়: এই লাইন খোঁজো, লেখা বদলাও, ওই বোতাম সরাও। দশটা জিনিস বদলাতে পারলে একটা ভুলবেনই। React-এ আপনি বলেন **এই অবস্থায় পাতাটা কেমন দেখাবে**, আর পাতা বদলায় React।

## ছবি

<!-- viz:g14-state -->

## ধাপ 1: শূন্য

**আগে JavaScript-এর ছয়টা টুকরো।** প্রতিটা React ফাইলে এগুলো দেখবেন। Python জানলে ডান দিকটা সাহায্য করবে:

| JavaScript | মানে | Python-এ |
|---|---|---|
| `const x = 5` | এমন নাম, যাকে আর নতুন মান দেওয়া হয় না | `x = 5` |
| `(s) => s.id` | নামহীন ছোট একটা function | `lambda s: s.id` |
| `const { title } = source` | Object থেকে `title` বের করে নাও | `title = source["title"]` |
| `const [a, b] = pair` | প্রথম আর দ্বিতীয় জিনিসটা নাও | `a, b = pair` |
| `[...list, x]` | **নতুন** একটা তালিকা: পুরোনোটার সব, তারপর `x` | `[*list, x]` |
| `list.map((s) => s.id)` | প্রতিটার ওপর কাজ করে নতুন তালিকা পাও | `[s.id for s in list]` |

**1. Component হলো এমন function, যা HTML-এর মতো লেখা (JSX) ফেরত দেয়।**

```tsx
function SourceRow({ title, status }: { title: string; status: string }) {
  return <li>{title} <b>{status}</b></li>;
}

<SourceRow title="Menu" status="done" />
```

`title` আর `status` হলো **props**: বাইরে থেকে আসা মান, argument-এর মতো। `{...}` পাতার ভেতরে JavaScript-এর মান বসায়।

**2. State হলো component-এর স্মৃতি।**

```tsx
const [sources, setSources] = useState<SourceRead[]>([]);
```

`sources` এখনকার মান। `setSources(newList)` সেটা বদলায়, আর React component-টা আবার আঁকে। সরাসরি **কখনো** বদলাবেন না: `sources.push(x)` করলে React কিছুই টের পায় না।

**3. তালিকায় key লাগে।** `sources.map((s) => <SourceRow key={s.id} {...s} />)`। তালিকা বদলালে কোন সারি কোনটা, key সেটা React-কে বলে। id দিন, তালিকার জায়গার নম্বর নয়।

## ধাপ 2: মাঝারি

**4. TypeScript চালানোর আগেই ভুল ধরে।**

```ts
type LoadState = "loading" | "ready" | "failed";
let state: LoadState = "redy";      // red line in the editor: a typing mistake
```

`{ type: "delta"; text: string } | { type: "error"; code: string }`-এর মতো type হলো *union*। `if (message.type === "delta")`-এর পরে TypeScript জানে `text` আছে। Kothok-এর chat বার্তা এভাবেই চলে: [chatSocket.ts](../../../kothok/frontend/src/api/chatSocket.ts)।

**5. Effect কথা বলে বাইরের জগতের সাথে।** তথ্য আনা, timer আর socket আঁকার কাজ নয়। এগুলোর জায়গা `useEffect`:

```tsx
useEffect(() => {
  const timer = setTimeout(refresh, 3000);
  return () => clearTimeout(timer);        // clean up when the component leaves
}, [refresh]);                             // run again only when this changes
```

পরিষ্কার করতে ভুললে অন্য পাতায় গিয়েও timer চলতে থাকে। শেষের তালিকা ভুললে effect **প্রতিবার** আঁকার পরে চলে।

**6. পাতার সব অবস্থা।** নতুনরা শুধু "ready" আঁকে। আসল পাতায় আরও থাকে *loading*, *failed*, *empty* আর *সাইন ইন করা নেই*। ঠিক এর জন্যই [SourcesManager.tsx](../../../kothok/frontend/src/components/SourcesManager.tsx)-তে `LoadState` নামে একটা type আছে।

**7. State নামে নিচে, ঘটনা ওঠে ওপরে।** Parent তালিকা রাখে আর form-কে দেয় `onAdded` function। Form সেটা ডাকে। তাই সত্যি একটাই, দুটো আলাদা তালিকা নয়।

## ধাপ 3: গভীর

**8. "আবার আঁকা" মানে কী।** React আপনার function ডাকে আর নতুন একটা বর্ণনা পায়। পুরোনোটার সাথে মিলিয়ে আসল পাতায় শুধু তফাতটুকু বদলায়। তাই component বারবার ডাকা সাধারণত সস্তা। ধীর হয় ভেতরের বড় হিসাব, আর খুব লম্বা তালিকা।

**9. দেরিতে আসা পুরোনো উত্তর।** আপনি তালিকা চাইলেন। উত্তর ধীর। এর মধ্যে একটা source মুছে আবার চাইলেন। নতুন উত্তর আগে এল, তারপর **পুরোনোটা**, আর মোছা source ফিরে এল! Kothok-এর সমাধান একটা গণনা:

```tsx
const version = ++listVersion.current;
const { data } = await apiClient.GET("/api/v1/sources");
if (data && version === listVersion.current) setSources(data.items);
```

শুধু সবচেয়ে নতুন প্রশ্নটাই তালিকা বদলাতে পারে। `useRef` এমন স্মৃতি, যা বদলালে আবার আঁকা হয় **না**।

**10. বারবার জিজ্ঞেস, তবে ভদ্রভাবে।** ফাইল পড়া চলার সময় পাতা প্রতি 3 সেকেন্ডে জিজ্ঞেস করে। পরের timer চালু করার **আগে** উত্তরের অপেক্ষা করে, তাই ধীর উত্তর জমে যায় না। কোনো কাজ না থাকলে থামে।

**11. আগের মান নিরাপদে ব্যবহার।** `setSources((prev) => [source, ...prev])` সবচেয়ে নতুন state পায়। `setSources([source, ...sources])` নেয় আঁকার সময়ের তালিকা, যা পুরোনো হতে পারে।

**12. `useMemo` আর `useCallback`** দুবার আঁকার মাঝে একটা মান বা function ধরে রাখে। Kothok `refresh`-এর জন্য `useCallback` ব্যবহার করে, কারণ একটা effect এর ওপর নির্ভর করে। সব জায়গায় বসাবেন না: পড়তে সময় নেয়, আর কমই কাজে লাগে। আগে React DevTools দিয়ে মাপুন।

**13. কখন library নেওয়া পোষায়?** Loading, error, আবার চেষ্টা, পুরোনো উত্তর: প্রতিটা পাতায় এগুলো লিখতে হয়। *TanStack Query* এটা আপনার হয়ে করে। Kothok-এর পরিকল্পনায় আছে, এখনও বসানো হয়নি। তিনটা পাতার জন্য নিজের কোডই চলে; তিরিশটার জন্য চলে না।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-g14 -->

## অনুশীলন

- 🟢 State নিজের চোখে দেখুন। [ছোট এই পাতায়](../../experiments/react/index.html) React ছাড়াই 20 লাইনে `useState`-এর মূল ভাবনাটা আছে। **Wrong** দুবার চাপুন, তারপর **Right** একবার। কয়বার আঁকা হলো, আর একসাথে তিনটা নতুন লাইন এল কেন?

```bash
xdg-open experiments/react/index.html
```

- 🟢 [SourcesManager.tsx](../../../kothok/frontend/src/components/SourcesManager.tsx) খুলুন। প্রতিটা `useState` খুঁজে এক বাক্যে বলুন কোনটা কী মনে রাখে।
- 🟡 Backend যদি `"paused"` নামে নতুন status যোগ করে, `STATUS_STYLES`-এ কী হয়? কে আপনাকে জানায়, আর কখন?
- 🔴 কাগজে: একটা খোঁজার ঘর, যা টাইপ করার সময়ই API-কে জিজ্ঞেস করে। এই গাইডের কোন দুটো সমস্যা আসে, আর কীভাবে মেটাবেন?

## নিজেকে যাচাই করুন

<details><summary>আপনি sources.push(x) লিখলেন, পাতা বদলাল না। কেন?</summary>

React পুরোনো আর নতুন মান মেলায়। তালিকার object একই, তাই কিছু আলাদা মনে হয় না। নতুন একটা তালিকা বানান।
</details>
<details><summary>Timer-এর effect একটা function ফেরত দেয় কেন?</summary>

Component চলে গেলে, বা effect আবার চলার আগে, React সেটা ডাকে। না থাকলে পুরোনো timer চলতেই থাকে।
</details>

## সারাংশ

প্রতিটা অবস্থার জন্য পাতার বর্ণনা দিন, আর বদলান শুধু state। Effect বাইরের জগতের জন্য, আর তারা পরিষ্কার করে যায়। শুরু থেকেই loading, error আর পুরোনো উত্তরের কথা ভাবুন।
