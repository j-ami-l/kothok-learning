"use client";
/** Interactive pictures about time and size. */
import { useEffect, useRef, useState } from "react";
import { useCalm } from "../browser";
import { Bar, Button, Check, Controls, fmt, Frame, Legend, Message, Row, Slider, Tabs, useT, type Colour } from "./parts";

type Job = { name: string; ms: number; at: [number, number]; k: Colour };
/** Two ways to do the same jobs, on one clock. */
function Race({ sub, jobs, ends, unit, scale, option }: { sub: string; jobs: Job[]; ends: (early: boolean) => [number, number]; unit: string; scale: number; option?: string }) {
  const t = useT(), calm = useCalm(), [now, setNow] = useState(-1), [early, setEarly] = useState(false), frame = useRef(0);
  useEffect(() => () => cancelAnimationFrame(frame.current), []);
  const total = ends(false)[0];
  const go = (hit: boolean) => {
    cancelAnimationFrame(frame.current);
    const max = Math.max(...ends(hit)), start = performance.now();
    if (calm) return setNow(max);
    const tick = (n: number) => { const at = Math.min(max, Math.max(0, n - start) / scale); setNow(at); if (at < max) frame.current = requestAnimationFrame(tick); };
    frame.current = requestAnimationFrame(tick);
  };
  return (
    <Frame sub={sub}>
      <div className="cols">{(["One after another", "At the same time"] as const).map((name, p) => {
        const end = ends(early)[p]!, clock = Math.min(now, end);
        return (
          <div key={name}><b>{t(name)}</b>
            {jobs.map((j) => { const s = j.at[p]!, w = Math.max(0, Math.min(clock, s + j.ms) - s); return <Bar key={j.name} name={j.name} value={now < 0 ? "" : w >= j.ms ? "✓" : now >= end ? "stopped" : ""}><div className={`bar k-${j.k}`} style={{ marginLeft: `${(s / total) * 100}%`, width: `${(w / total) * 100}%`, minWidth: w ? undefined : 0 }} /></Bar>; })}
            <div className="big">{now < 0 ? "\u00a0" : t(`${Math.round(clock * 10) / 10}${unit}${now >= end ? " – finished" : ""}`)}</div>
          </div>
        );
      })}</div>
      <Controls><Button main text="Start both" onClick={() => go(early)} />{option && <Check name={option} on={early} set={(v) => { setEarly(v); go(v); }} />}</Controls>
    </Frame>
  );
}
const cookEnds = (): [number, number] => [30, 11], helperEnds = (hit: boolean): [number, number] => (hit ? [1, 1] : [41, 35]);
export const CookRace = () => <Race sub="Each pot needs 10 minutes to cook by itself." ends={cookEnds} unit=" min" scale={130}
  jobs={[{ name: "Pot A", ms: 10, at: [0, 0], k: "knowledge" }, { name: "Pot B", ms: 10, at: [10, 0.5], k: "knowledge" }, { name: "Pot C", ms: 10, at: [20, 1], k: "knowledge" }]} />;
export const HelperRace = () => <Race sub="Slowed down about 80 times, so that you can see it." ends={helperEnds} unit=" ms" scale={80} option="The cache knows the answer"
  jobs={[{ name: "Cache", ms: 1, at: [0, 0], k: "knowledge" }, { name: "Facts", ms: 5, at: [1, 0], k: "knowledge" }, { name: "Embedding", ms: 20, at: [6, 0], k: "ai" }, { name: "Search", ms: 15, at: [26, 20], k: "ai" }]} />;

const ITEMS: [string, number, boolean][] = [["Chat box, our code", 10, true], ["Preact", 5, true], ["bn and en texts", 3, true], ["React + Next.js", 102, false], ["Date library", 20, false], ["Icon library, everything", 60, false], ["Voice (LiveKit) at once", 120, false]];
export function BundleBudget() {
  const t = useT(), [on, setOn] = useState(ITEMS.map((i) => i[2])), sum = ITEMS.reduce((a, i, k) => a + (on[k] ? i[1] : 0), 0), scale = Math.max(110, sum);
  return (
    <Frame sub="Only React + Next.js (102 KB) is measured in Kothok. The others are rough examples for practice: measure before you decide.">
      <div className="stack">{ITEMS.map(([n, kb], k) => on[k] && <div key={n} className="k-ai" style={{ width: `${(kb / scale) * 100}%` }} data-tip={t(`${n}: ${kb} KB`)} />)}<span className="goal" style={{ left: `${(50 / scale) * 100}%` }}>{t("limit 50 KB")}</span></div>
      <Message good={sum <= 50} text={sum <= 50 ? `✓ ${sum} KB. CI lets it through.` : `✕ ${sum} KB. CI says no: ${sum - 50} KB too much.`} />
      {ITEMS.map(([n, kb], k) => <Check key={n} name={`${n}, ${kb} KB`} on={on[k]!} set={(v) => setOn(on.map((x, i) => (i === k ? v : x)))} />)}
      <p className="small">{t("Voice is needed, but not at the start. Loaded only after a click on “Call”, it does not count against the 50 KB.")}</p>
    </Frame>
  );
}

// [layer, which changes touch it (1 = library, 2 = code), seconds]
const GOOD: [string, number, number][] = [["FROM python:3.12", 0, 8], ["COPY pyproject.toml uv.lock", 1, 1], ["RUN uv sync   (install libraries)", 0, 45], ["COPY app/   (your code)", 2, 1]];
const POOR: [string, number, number][] = [GOOD[0]!, ["COPY . .   (everything)", 3, 1], GOOD[2]!];
export function BuildLayers() {
  const t = useT(), [good, setGood] = useState(true), [change, setChange] = useState(2);
  const order = good ? GOOD : POOR, first = order.findIndex(([, k]) => k & change), dirty = (i: number) => first >= 0 && i >= first;
  return (
    <Frame sub="Docker reads from top to bottom. After the first changed layer, everything below is made new. The times are examples.">
      <Tabs><Button text="Libraries first, then code" pressed={good} onClick={() => setGood(true)} /><Button text="Everything at once" pressed={!good} onClick={() => setGood(false)} /></Tabs>
      {order.map(([n, , s], i) => <Row key={n} code look={dirty(i) ? "bad" : "hit"} left={t(n)} right={t(dirty(i) ? `built again, ${s} s` : "✓ from the cache")} />)}
      <Message text={`Build time: about ${order.reduce((a, l, i) => a + (dirty(i) ? l[2] : 0), 0)} s`} />
      <Controls>{([["I changed one line of code", 2], ["I added a library", 1], ["I changed nothing", 0]] as const).map(([text, v]) => <Button key={v} text={text} pressed={change === v} onClick={() => setChange(v)} />)}</Controls>
    </Frame>
  );
}

export function RealNumbers() {
  const rows = [["/health", 1.43, "p50 1.4 ms, p95 1.9 ms"], ["/auth/me", 1.67, "p50 1.7 ms, p95 2.2 ms"], ["/agents/versions", 3.6, "p50 3.6 ms, p95 5.9 ms"], ["/sources", 4.53, "p50 4.5 ms, p95 6.2 ms"]] as const;
  return <Frame sub="Measured 300 times each, one after another, on one laptop.">{rows.map(([n, v, tip]) => <Bar key={n} name={n} value={`${v.toFixed(1)} ms`}><div className="bar k-ai" style={{ width: `${(v / 5) * 100}%` }} data-tip={tip} /></Bar>)}</Frame>;
}

export function ConnectionQueue() {
  const t = useT(), [n, setN] = useState(5), inside = Math.min(15, n), rate = Math.min(n / 0.0045, 540);
  return (
    <Frame sub="A simple model made from the measured numbers. It does not show the collapse at very high load.">
      <Slider name="People at the same time:" min={1} max={60} value={n} set={setN} />
      <b>{t("Using a database connection")}</b><div className="dots">{Array.from({ length: 15 }, (_, i) => <i key={i} className={i < inside ? "seat" : "free"} />)}</div>
      <b>{t("Waiting for a connection")}</b><div className="dots">{n > 15 ? Array.from({ length: n - 15 }, (_, i) => <i key={i} />) : t("nobody")}</div>
      <Message text={`Each person waits about ${fmt((n / rate) * 1000)}. Finished: about ${Math.round(rate)} per second.`} />
      <p className="small">{t(n < 3 ? "There is free time: more people make the server more useful." : n <= 15 ? "The server is full, but everybody has a connection. More people now only means more waiting." : `${n - 15} people wait for a connection. The server is not faster because of them.`)}</p>
    </Frame>
  );
}

const CROWD = [1, 5, 20, 50, 100];
function LineChart({ name, data, max, unit, ticks }: { name: string; data: number[]; max: number; unit: string; ticks: number[] }) {
  const t = useT(), x = (v: number) => 48 + (v / 100) * 360, y = (v: number) => 185 - (v / max) * 150;
  return (
    <div><b>{t(name)}</b><svg viewBox="0 0 440 230" className="chart" style={{ "--w": "440px", minWidth: 0 }} role="img" aria-label={t(name)}>
      {ticks.map((v) => <g key={v}><line x1="48" x2="420" y1={y(v)} y2={y(v)} className="grid" /><text x="42" y={y(v) + 4} textAnchor="end">{v}</text></g>)}
      {CROWD.slice(1).map((v) => <text key={v} x={x(v)} y="204" textAnchor="middle">{v}</text>)}
      <text x="228" y="224" textAnchor="middle">{t("people at once")}</text>
      <path d={`M${data.map((v, i) => `${x(CROWD[i]!)} ${y(v)}`).join("L")}`} fill="none" stroke="var(--ai)" strokeWidth="2" />
      {data.map((v, i) => <g key={i}><circle cx={x(CROWD[i]!)} cy={y(v)} r="4.5" fill="var(--ai)" stroke="var(--panel)" strokeWidth="2" /><circle cx={x(CROWD[i]!)} cy={y(v)} r="14" className="hitp" data-tip={t(`${CROWD[i]} people: ${v} ${unit}`)} /></g>)}
    </svg></div>
  );
}
export const LoadCharts = () => (
  <Frame sub="Measured. Move over a point for the exact number.">
    <div className="cols"><LineChart name="Waiting time, p50 (ms)" data={[4.5, 8, 34, 80, 429]} max={450} unit="ms" ticks={[0, 150, 300, 450]} /><LineChart name="Finished requests per second" data={[213, 540, 537, 402, 109]} max={600} unit="per second" ticks={[0, 200, 400, 600]} /></div>
  </Frame>
);

// round trip in ms, megabits per second, ms to run the JavaScript
const NETS: Record<string, [number, number, number]> = { "Home Wi-Fi": [20, 50, 60], "4G phone": [60, 10, 200], "Slow phone": [150, 1.6, 400] };
function load(net: string, half: boolean, noTls: boolean, again: boolean) {
  const [trip, speed, cpu] = NETS[net]!, down = (kb: number) => (kb * 8) / speed, bars: { name: string; from: number; ms: number; k: Colour }[] = [];
  const put = (name: string, ms: number, k: Colour, from: number) => { bars.push({ name, from, ms, k }); return from + ms; };
  let at = put("TCP hello", trip, "people", put("DNS", trip, "people", 0));
  if (!noTls) at = put("TLS secret", trip, "people", at);
  at = put("HTML", trip + 5 + down(8), "ai", at);
  const seen = again ? at : put("CSS", trip + down(5), "ai", at), script = again ? at : put("JavaScript", trip + down((half ? 68 : 136) + 5), "ai", at);
  const run = put("Run + hydrate", half ? cpu / 2 : cpu, "knowledge", script);
  return { bars, seen, run, end: put("Data from API", trip + 5, "ai", run) };
}
export function PageLoad() {
  const t = useT(), [net, setNet] = useState("4G phone"), [half, setHalf] = useState(false), [noTls, setNoTls] = useState(false), [again, setAgain] = useState(false);
  const { bars, seen, run, end } = load(net, half, noTls, again);
  return (
    <Frame sub="A calculation: file sizes are Kothok's real ones (CSS 5 KB, JavaScript 136 KB). Network, phone speed and an 8 KB page are examples.">
      <Tabs>{Object.keys(NETS).map((n) => <Button key={n} text={n} pressed={n === net} onClick={() => setNet(n)} />)}</Tabs>
      {bars.map((b) => <Bar key={b.name} name={b.name} value={fmt(b.ms)}><div className={`bar k-${b.k}`} style={{ marginLeft: `${(b.from / end) * 100}%`, width: `${(b.ms / end) * 100}%` }} data-tip={t(`${b.name}: from ${Math.round(b.from)} to ${Math.round(b.from + b.ms)} ms`)} /></Bar>)}
      <Legend items={[["people", "saying hello"], ["ai", "downloading"], ["knowledge", "work in the browser"]]} />
      <Message text={`You see it after ${fmt(seen)}, can click after ${fmt(run)}, and have your data after ${fmt(end)}.`} />
      <Check name="Half the JavaScript" on={half} set={setHalf} /><Check name="No TLS trip" on={noTls} set={setNoTls} /><Check name="Second visit (files are kept)" on={again} set={setAgain} />
    </Frame>
  );
}

export function BundleSquares() {
  const t = useT(), size = (kb: number) => Math.sqrt(kb / 136) * 56;
  return (
    <Frame sub="The area of each square is its real size.">
      <div className="squares">{([["All dashboard JavaScript", 975], ["The same, gzip", 306], ["What the Sources page needs", 136]] as const).map(([n, kb]) => <div key={n}><div className="k-ai square" style={{ width: size(kb), height: size(kb) }} data-tip={t(`${n}: ${kb} KB`)} /><b>{kb} KB</b><div className="small">{t(n)}</div></div>)}</div>
      <p>{t("And the folder node_modules (745 MB)? On this scale its square would be more than 4000 pixels wide: larger than most screens.")}</p>
    </Frame>
  );
}

const PAGES = [["Sources", 136, 4.6], ["Sign in", 135, 3.6], ["Chat", 134, 1.8], ["Home", 132, 2.4], ["Members", 126, 3.3], ["New workspace", 125, 2.6], ["Dashboard", 120, 0.3], ["Agent", 119, 2]] as const;
export function PageSizes() {
  const t = useT();
  return (
    <Frame sub="Kilobytes of JavaScript after gzip. 102 KB of each bar is shared by all pages.">
      {PAGES.map(([n, all, own]) => <Bar key={n} name={n} value={`${all} KB`}><div className="split">{([[102, "ai", "shared"], [all - 102 - own, "knowledge", "helpers"], [own, "people", "only this page"]] as const).map(([kb, k, what]) => <div key={k} className={`bar k-${k}`} style={{ width: `${(kb / 140) * 100}%` }} data-tip={t(`${n}: ${what} ${kb.toFixed(1)} KB`)} />)}</div></Bar>)}
      <Legend items={[["ai", "shared by all (React, Next.js)"], ["knowledge", "helpers (translations, API client)"], ["people", "only this page"]]} />
    </Frame>
  );
}
