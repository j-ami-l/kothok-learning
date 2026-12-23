"use client";
/** Interactive pictures that explain an idea. */
import { useEffect, useRef, useState } from "react";
import { useCalm } from "../browser";
import { Button, Check, Controls, fmt, Frame, Legend, Message, Row, Slider, Tabs, useT, Bar } from "./parts";

export function RowSecurity() {
  const t = useT(), [on, setOn] = useState(true), [who, setWho] = useState("red-shop");
  const rows = [["red-shop", "menu.pdf"], ["red-shop", "prices.csv"], ["blue-shop", "secret-plan.docx"]] as const;
  const n = rows.filter(([w]) => w === who).length;
  return (
    <Frame sub="The query is always the same, and the developer forgot the filter.">
      <Tabs>{[["red-shop", "Signed in at red-shop"], ["blue-shop", "Signed in at blue-shop"], ["", "Workspace not set"]].map(([w = "", text = ""]) => <Button key={text} text={text} pressed={who === w} onClick={() => setWho(w)} />)}</Tabs>
      <div className="code"><pre>SELECT * FROM source;</pre></div>
      <div aria-live="polite">{rows.map(([w, name]) => {
        const see = !on || w === who, leak = see && w !== who;
        return <div key={name} className={`rowline ${see ? (leak ? "bad" : "hit") : "off"}`}><code>{w}</code><span>{name}</span><span>{t(see ? (leak ? "✕ leaked" : "✓ shown") : "does not exist for you")}</span></div>;
      })}</div>
      <Message good={on} text={!on ? "✕ Everybody sees everything" : who ? `✓ ${n} row${n === 1 ? "" : "s"}, only from ${who}` : "✓ No workspace set: no rows at all (fail closed)"} />
      <Check name="Row-Level Security is on" on={on} set={setOn} />
    </Frame>
  );
}

const PARTS = ["# Delivery\nInside Dhaka 60 taka. Outside Dhaka 120 taka. We send every day except Friday.\n", "# Return\nYou can return things in 7 days. Bring the receipt.\n", "# Payment\nbKash, Nagad, or cash when it arrives.\n"];
function cutBlind(size: number) {
  const all = PARTS.join(""), out: string[] = [];
  for (let i = 0; i < all.length; i += size) out.push(all.slice(i, i + size));
  return out;
}
function cutWell(size: number) {
  return PARTS.flatMap((p) => {
    const out: string[] = [];
    let c = "";
    for (const s of p.match(/[^.\n]+[.\n]+\s?/g) ?? [p]) { if (c && (c + s).length > size) { out.push(c); c = ""; } c += s; }
    return [...out, c];
  });
}
export function Chunks() {
  const t = useT(), [size, setSize] = useState(90), [blind, setBlind] = useState(true);
  const cs = blind ? cutBlind(size) : cutWell(size);
  const broken = cs.slice(0, -1).filter((c) => !/[.\n]\s*$/.test(c)).length, mix = cs.filter((c) => (c.match(/#/g) ?? []).length > 1 || /[.\n]\s*# /.test(c)).length;
  return (
    <Frame sub="Each colour is one chunk. (Kothok's real limit is 1200 characters. Here it is small, so you can see it.)">
      <Tabs><Button text="Cut every N characters" pressed={blind} onClick={() => setBlind(true)} /><Button text="Cut at headings and sentences" pressed={!blind} onClick={() => setBlind(false)} /></Tabs>
      <Slider name="Largest chunk:" min={50} max={220} step={5} value={size} set={setSize} unit=" characters" />
      <div className="bubble" style={{ whiteSpace: "pre-wrap" }}>{cs.map((c, i) => <span key={i} className="seg" data-tip={t(`Chunk ${i + 1}, ${c.length} characters`)}>{c}</span>)}</div>
      <Message big={false} good={broken + mix === 0} text={`${cs.length} chunks. Sentences cut in the middle: ${broken}. Chunks that mix two topics: ${mix}.`} />
    </Frame>
  );
}

export function Releases() {
  const t = useT(), [r, setR] = useState(2);
  const facts: [string, number, number][] = [["Delivery fee: 60", 1, 3], ["Delivery fee: 70", 3, 99], ["Return: 7 days", 1, 99], ["Open on Friday: yes", 4, 99]];
  return (
    <Frame sub="Move the slider. Nothing is ever overwritten: each fact knows from and to.">
      <Slider name="Release" min={1} max={4} value={r} set={setR} />
      <Message text={`An agent on release ${r} knows:`} />
      {facts.map(([n, a, b]) => <Row key={n} look={r >= a && r < b ? "hit" : "off"} left={t(n)} right={t(`from ${a}${b < 99 ? ` to ${b}` : ""}`)} />)}
    </Frame>
  );
}

const WHAT: Record<string, string> = { A: "Delivery cost", B: "Dhaka: 60 taka", C: "Opening hours", D: "Outside: 120" };
export function JoinLists() {
  const t = useT(), [lists, setLists] = useState([["A", "B", "C", "D"], ["B", "D", "A", "C"]]);
  const up = (li: number, i: number) => setLists(lists.map((l, k) => { if (k !== li) return l; const m = [...l]; [m[i - 1], m[i]] = [m[i]!, m[i - 1]!]; return m; }));
  const score = Object.keys(WHAT).map((k) => { const [a = 0, b = 0] = lists.map((l) => l.indexOf(k) + 1); return { k, a, b, s: 1 / (60 + a) + 1 / (60 + b) }; }).sort((x, y) => y.s - x.s);
  return (
    <Frame sub="Press ▲ to move a chunk up in one list, and see who wins.">
      <div className="cols">
        {lists.map((l, li) => <div key={li}><b>{t(["By meaning", "By letters"][li]!)}</b>{l.map((k, i) => <div key={k} className="rowline ctl"><b>{i + 1}</b><span>{t(`${k}  ${WHAT[k]}`)}</span><span><Button text="▲" label={`▲ ${k}  ${WHAT[k]}`} disabled={!i} onClick={() => up(li, i)} /></span></div>)}</div>)}
        <div><b>{t("Joined (RRF)")}</b>{score.map((r, i) => <div key={r.k} className={`rowline ${i ? "" : "hit"}`}><b>{i + 1}</b><span>{t(`${r.k}  ${WHAT[r.k]}`)}</span><span className="small">{`1/${60 + r.a} + 1/${60 + r.b} = ${r.s.toFixed(4)}`}</span></div>)}</div>
      </div>
      <p className="small">{t("Two chunks can have the same score. Then the real program needs one more rule, for example the ID, so that the order never jumps.")}</p>
    </Frame>
  );
}

const ANSWER = "হ্যাঁ, ঢাকার ভিতরে ডেলিভারি চার্জ ৬০ টাকা, আর ঢাকার বাইরে ১২০ টাকা।".split(" ");
export function AnswerStream() {
  const t = useT(), calm = useCalm(), [n, setN] = useState(-1), timers = useRef<ReturnType<typeof setTimeout>[]>([]);
  useEffect(() => () => timers.current.forEach(clearTimeout), []);
  const first = 400, per = 60, end = first + (ANSWER.length - 1) * per, all = n >= ANSWER.length;
  const go = () => {
    timers.current.forEach(clearTimeout);
    setN(0);
    timers.current = ANSWER.map((_, i) => setTimeout(() => setN(i + 1), (first + i * per) * (calm ? 0 : 3)));
  };
  const cell = (name: string, text: string, note: string) => <div><b>{t(name)}</b><div className="bubble" lang="bn">{text}</div><div className="small" aria-live="polite">{note && t(note)}</div></div>;
  return (
    <Frame sub="Both finish at the same moment. Slowed down three times.">
      <div className="cols">
        {cell("Words one by one", n < 0 ? " " : n ? ANSWER.slice(0, n).join(" ") : "…", n < 0 ? "" : n ? `First word after ${first} ms` : "waiting")}
        {cell("Everything at the end", n < 0 ? " " : all ? ANSWER.join(" ") : "…", n < 0 ? "" : all ? `First word after ${end} ms` : "waiting")}
      </div>
      <Controls><Button main text="Ask the question" onClick={go} /></Controls>
    </Frame>
  );
}

const TURN = [["Notice silence (VAD)", 300, 100, 800, "people"], ["Speech to text", 250, 80, 800, "ai"], ["Our own work", 40, 5, 300, "knowledge"], ["Reranker", 0, 0, 120, "knowledge"], ["Language model", 400, 100, 1500, "ai"], ["Text to speech", 200, 60, 700, "ai"], ["Network", 65, 10, 400, "people"]] as const;
export function AnswerBudget() {
  const t = useT(), [ms, setMs] = useState<number[]>(TURN.map((p) => p[1]));
  const sum = ms.reduce((a, b) => a + b, 0), scale = Math.max(2400, sum), biggest = TURN[ms.indexOf(Math.max(...ms))]![0], own = Math.round(((ms[2]! + ms[3]!) / sum) * 100);
  return (
    <Frame sub="Move the sliders. The dashed line is the target: 1.5 seconds.">
      <div className="stack">
        {TURN.map(([n, , , , k], i) => ms[i]! > 0 && <div key={n} className={`k-${k}`} style={{ width: `${(ms[i]! / scale) * 100}%` }} data-tip={t(`${n}: ${ms[i]} ms`)} />)}
        <span className="goal" style={{ left: `${(1500 / scale) * 100}%` }}>{t("target 1500 ms")}</span>
      </div>
      <Legend items={[["people", "waiting and network"], ["ai", "AI models"], ["knowledge", "our own work"]]} />
      <Message good={sum <= 1500} text={`${sum <= 1500 ? "✓" : "✕"} ${sum} ms. Biggest block: ${biggest.toLowerCase()}. Our own code: ${own}%.`} />
      <div className="cols">{TURN.map(([n, , min, max], i) => <Slider key={n} name={`${n}:`} min={min} max={max} step={5} unit=" ms" value={ms[i]!} set={(v) => setMs(ms.map((x, k) => (k === i ? v : x)))} />)}</div>
    </Frame>
  );
}

const WAITS = [0.8, 0.85, 0.9, 0.9, 0.95, 1, 1, 1, 1.05, 1.1, 1.1, 1.1, 1.15, 1.2, 1.2, 1.25, 1.3, 1.4];
export function Percentiles() {
  const t = useT(), [slow, setSlow] = useState(9), d = [...WAITS, slow, slow].sort((a, b) => a - b), x = (s: number) => 30 + (s / 12) * 840;
  const avg = d.reduce((a, b) => a + b) / 20, p50 = d[9]!, p95 = d[18]!;
  const dots = d.map((s, i) => ({ s, up: d.slice(0, i + 1).filter((o) => o.toFixed(1) === s.toFixed(1)).length }));
  return (
    <Frame sub="20 customers. Each dot is one wait. Make two of them slower.">
      <Slider name="The two slow customers wait:" min={1.5} max={11} step={0.5} unit=" s" value={slow} set={setSlow} />
      <div className="scroll" tabIndex={0}><svg viewBox="0 0 900 140" className="chart" style={{ "--w": "900px" }} role="img" aria-label={t("Dots on a time line")}>
        <line x1="30" x2="870" y1="110" y2="110" className="grid" />
        {[0, 2, 4, 6, 8, 10, 12].map((s) => <text key={s} x={x(s)} y="130" textAnchor="middle">{s} s</text>)}
        {dots.map(({ s, up }, i) => <circle key={i} cx={x(s)} cy={110 - up * 11} r="5" fill="var(--ai)" stroke="var(--panel)" data-tip={t(`${s} seconds`)} />)}
        {([["p50", p50, 34], ["average", avg, 18], ["p95", p95, 34]] as const).map(([n, s, y]) => <g key={n}><line x1={x(s)} x2={x(s)} y1={y + 4} y2="110" stroke="var(--ink)" strokeDasharray="3 3" /><text x={x(s) + (n === "p50" ? -5 : 5)} y={y} className="v" textAnchor={n === "p50" ? "end" : "start"}>{t(`${n} ${s.toFixed(1)} s`)}</text></g>)}
      </svg></div>
      <Message big={false} text={`Half of the customers wait ${p50.toFixed(1)} s or less. The average says ${avg.toFixed(1)} s. p95 shows the unlucky ones: ${p95.toFixed(1)} s.`} />
    </Frame>
  );
}

type Asked = { text: string; key?: string; hit?: boolean };
export function CacheKeys() {
  const t = useT(), [rel, setRel] = useState(7), name = (ws: string, q: string) => `kothok:ans:${ws}:${rel}:${q}`;
  const [log, setLog] = useState<Asked[]>([{ text: "red shop", key: "kothok:ans:red:7:a91f", hit: false }]);
  const ask = (ws: string, q: string, text: string) => { const key = name(ws, q); setLog([{ text, key, hit: log.some((l) => l.key === key) }, ...log]); };
  return (
    <Frame sub="The key is workspace + release + question. If any part changes, it is a different key.">
      <Controls>
        <Button main text="Red shop: “Delivery charge?”" onClick={() => ask("red", "a91f", "red shop")} />
        <Button text="Blue shop: the same question" onClick={() => ask("blue", "a91f", "blue shop")} />
        <Button text="Red shop: “When are you open?”" onClick={() => ask("red", "c07b", "red shop")} />
        <Button text="Owner publishes a new price" onClick={() => { setRel(rel + 1); setLog([{ text: `New release: ${rel + 1}. All old keys are now never asked again.` }, ...log]); }} />
      </Controls>
      <div className="log" aria-live="polite">{log.map((l, i) => <div key={log.length - i} className={`rowline ${l.hit ? "hit" : ""}`}>{l.key ? <><span>{t(l.text)}</span><code>{l.key}</code><span className={l.hit ? "good" : ""}>{t(l.hit ? "✓ hit, about 1 ms" : "miss, about 400 ms")}</span></> : t(l.text)}</div>)}</div>
    </Frame>
  );
}

const MARKS = [["Accuracy", 94], ["Grounding", 92], ["Safety", 97], ["Handoff", 90], ["Policy", 95], ["Language", 88]] as const;
export function Gates() {
  const t = useT(), [marks, setMarks] = useState<number[]>(MARKS.map((m) => m[1])), [attack, setAttack] = useState(false), [bank, setBank] = useState(false), [yes, setYes] = useState(false);
  const s = Math.round(marks.reduce((a, b) => a + b, 0) / marks.length);
  const gates: [string, boolean][] = [["Every critical test passed", !attack], [`Score ${s} is high enough`, s >= 80], ["Reviewer said yes", !bank || yes]], bad = gates.findIndex((g) => !g[1]);
  return (
    <Frame sub="Example numbers. The total here is the simple average, and 80 is the example limit.">
      <Message good={bad < 0} text={bad < 0 ? `✓ READY with ${s}. The owner may press Publish.` : bad === 2 ? `Waiting for the reviewer (score ${s})` : `✕ Needs fixes, score ${s}`} />
      {gates.map(([n, ok], i) => <Row key={i} look={bad >= 0 && i > bad ? "off" : ok ? "hit" : "bad"} left={t(`Gate ${i + 1}: ${n}`)} right={t(ok ? "✓ open" : "✕ closed")} />)}
      <div className="cols">{MARKS.map(([n], i) => <Slider key={n} name={`${n}:`} min={0} max={100} value={marks[i]!} set={(v) => setMarks(marks.map((x, k) => (k === i ? v : x)))} />)}</div>
      <Check name="One attack test failed" on={attack} set={setAttack} /><Check name="It is a bank" on={bank} set={setBank} /><Check name="The compliance person approved" on={yes} set={setYes} />
    </Frame>
  );
}

type Mode = "LISTENING" | "THINKING" | "SPEAKING";
const MODES: Record<Mode, { says: string; events: [string, Mode, string][] }> = {
  LISTENING: { says: "I listen to you", events: [["You stop talking", "THINKING", "The sentence is finished. Search and model start."]] },
  THINKING: { says: "I look for the answer", events: [["First sound is ready", "SPEAKING", "The voice starts, although the rest is still being written."], ["You talk again", "LISTENING", "You were not finished. The started answer is cancelled."]] },
  SPEAKING: { says: "I talk", events: [["The sound is finished", "LISTENING", "Your turn."], ["You interrupt me", "LISTENING", "Barge-in: the sound stops at once, and the model is cancelled too."]] },
};
export function States() {
  const t = useT(), [mode, setMode] = useState<Mode>("LISTENING"), [log, setLog] = useState<string[]>([]);
  return (
    <Frame sub="Press what happens in the call, and watch the state change.">
      <div className="cols">{(Object.keys(MODES) as Mode[]).map((k) => <div key={k} className={`rowline state ${k === mode ? "hit" : ""}`}><b>{k}</b><span>{t(MODES[k].says)}</span></div>)}</div>
      <Controls>{MODES[mode].events.map(([n, to, why]) => <Button key={n} main text={n} onClick={() => { setLog([`${n}: ${mode} → ${to}. ${why}`, ...log]); setMode(to); }} />)}</Controls>
      <div className="log" aria-live="polite">{log.map((l, i) => <p key={log.length - i}>{t(l)}</p>)}</div>
    </Frame>
  );
}

export function Crowd() {
  const [n, setN] = useState(100);
  const rows = [["async def + await", 100 + n * 0.2, "good"], ["def (40 threads)", Math.ceil(n / 40) * 100 + n * 0.3, "knowledge"], ["async def + time.sleep", n * 101, "stop"]] as const, t = useT();
  return (
    <Frame sub="Each needs a wait of 100 ms. A simple model; the real measurement with 100 people is in the table below.">
      <Slider name="People at the same time:" min={2} max={200} value={n} set={setN} />
      {rows.map(([name, ms, k]) => <Bar key={name} name={name} value={fmt(ms)}><div className={`bar k-${k}`} style={{ width: `${(ms / rows[2][1]) * 100}%` }} data-tip={t(`${name}: ${fmt(ms)}`)} /></Bar>)}
      <Message big={false} text={`With ${n} people, the blocking way needs ${Math.round(rows[2][1] / rows[0][1])} times longer than await.`} />
    </Frame>
  );
}

type Dot = readonly [string, number, number];
const TEXTS: Dot[] = [["Delivery inside Dhaka: 60 taka", 72, 21], ["Outside Dhaka: 120 taka", 82, 36], ["Return within 7 days", 40, 62], ["Refund by bKash", 58, 80], ["Open 10 am to 8 pm", 15, 76], ["Closed on Friday", 10, 90]];
const ASKS: Dot[] = [["What does shipping cost?", 78, 27], ["Can I send it back?", 40, 70], ["When can I come?", 9.5, 58], ["Do you sell helicopters?", 88, 4]];
export function MeaningMap() {
  const t = useT(), [i, setI] = useState(0), q = ASKS[i]!, x = (v: number) => 30 + v * 4.6, y = (v: number) => 300 - v * 2.9;
  const cos = (a: Dot, b: Dot) => (a[1] * b[1] + a[2] * b[2]) / Math.hypot(a[1], a[2]) / Math.hypot(b[1], b[2]);
  const near = [...TEXTS].sort((a, b) => cos(b, q) - cos(a, q)).slice(0, 2);
  return (
    <Frame sub="Choose a question. The nearest texts by direction are found. The map is drawn by hand with two numbers; real models use hundreds.">
      <Tabs>{ASKS.map((a, k) => <Button key={a[0]} text={a[0]} pressed={k === i} onClick={() => setI(k)} />)}</Tabs>
      <div className="scroll" tabIndex={0}><svg viewBox="0 0 640 330" className="chart" style={{ "--w": "640px" }} role="img" aria-label={t("A map of meaning")}>
        {near.map((d) => <line key={d[0]} x1={x(0)} y1={y(0)} x2={x(d[1])} y2={y(d[2])} stroke="var(--knowledge)" strokeWidth="2" />)}
        <line className="aim" x1={x(0)} y1={y(0)} x2={x(q[1])} y2={y(q[2])} stroke="var(--people)" strokeWidth="3" strokeDasharray="6 4" />
        {TEXTS.map((d) => <g key={d[0]}><circle cx={x(d[1])} cy={y(d[2])} r="7" fill={near.includes(d) ? "var(--knowledge)" : "var(--program)"} /><text x={x(d[1]) + 12} y={y(d[2]) + 4} className={near.includes(d) ? "v" : ""}>{t(d[0])}</text></g>)}
        <circle cx={x(q[1])} cy={y(q[2])} r="8" fill="var(--people)" />
      </svg></div>
      <Legend items={[["people", "the question"], ["knowledge", "the two nearest texts"]]} />
      <Message big={false} text={i === 3 ? "Something is always the nearest, also for a helicopter. The order alone never says: we don't know this." : `Nearest: ${near[0]![0]}. Similarity ${cos(near[0]!, q).toFixed(3)}.`} />
    </Frame>
  );
}
