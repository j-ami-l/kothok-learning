"use client";
import { useEffect, useLayoutEffect, useMemo, useRef, useState, type KeyboardEvent } from "react";
import { fill, type Texts } from "@/lib/i18n";
import type { Walk, WalkFile, WalkStep } from "@/lib/walk";
import { useCalm } from "./browser";
import { Dots } from "./DiagramPlayer";
import { SiteLink } from "./SiteLink";
import { savedStep } from "./wayback";

const useBrowserLayout = typeof window === "undefined" ? useEffect : useLayoutEffect;

/** A map of the files, and the code of one or two files side by side. */
export function WalkPlayer({ data, links, x }: { data: Walk; links: Record<string, string>; x: Texts }) {
  const [at, setAt] = useState(0), [only, setOnly] = useState<string | null>(null), [playing, setPlaying] = useState(false);
  const [near, setNear] = useState<number | null>(null); // calling and called code in one file, far apart: hide the lines between
  const calm = useCalm(), stage = useRef<HTMLDivElement>(null), wire = useRef<SVGSVGElement>(null);
  const step = data.steps[at]!, last = data.steps.length - 1;
  const ids = only ? [only] : [...new Set(step.at.map((a) => a.file))];
  const show = (i: number) => { setOnly(null); setNear(null); setAt(i); };

  // Coming back from a file: go on at the same step
  useEffect(() => { const i = savedStep(data.id); if (i) queueMicrotask(() => setAt(Math.min(i, last))); }, [data.id, last]);
  useEffect(() => {
    if (!playing) return;
    const timer = setTimeout(() => { if (at >= last) setPlaying(false); else show(at + 1); }, 2200 + step.text.length * 45);
    return () => clearTimeout(timer);
  }, [playing, at, last, step]);

  useBrowserLayout(() => {
    const el = stage.current;
    if (!el || only) { wire.current?.setAttribute("visibility", "hidden"); return; }
    const pre = (id: string) => el.querySelector<HTMLElement>(`[data-file="${CSS.escape(id)}"] pre`)!;
    const row = (id: string, line: number | undefined) => pre(id).querySelector<HTMLElement>(`[data-l="${line}"]`)!;
    const names = [...new Set(step.at.map((a) => a.file))];
    const height = (id: string) => {
      const lines = step.at.filter((a) => a.file === id).flatMap((a) => a.lines).sort((a, b) => a - b), a = row(id, lines[0]), z = row(id, lines.at(-1));
      return { top: a.offsetTop, bottom: z.offsetTop + z.offsetHeight };
    };
    if (step.at.length > 1 && names.length < 2 && near !== 0) {
      const h = height(names[0]!);
      // measured first, then drawn again with fewer lines, before anything is painted
      if (h.bottom - h.top > pre(names[0]!).clientHeight - 20) { setNear(near === null ? 4 : near - 1); return; }
    }
    for (const id of names) {
      const box = pre(id);
      delete box.dataset.tall;
      const h = height(id);
      if (h.bottom - h.top > box.clientHeight - 10) box.dataset.tall = "";
      box.scrollTop = Math.max(0, (h.top + h.bottom) / 2 - box.clientHeight / 2);
    }
    // the line from the calling code to the called code
    const [from, to] = step.at, two = from && to && from.file !== to.file;
    const line = wire.current!.querySelector("path")!, end = wire.current!.querySelector("circle")!;
    const join = () => {
      if (!two) return;
      const o = el.getBoundingClientRect();
      const spot = (a: WalkStep["at"][number]) => {
        const box = pre(a.file).getBoundingClientRect(), s = row(a.file, a.lines[0]).getBoundingClientRect(), z = row(a.file, a.lines.at(-1)).getBoundingClientRect();
        return { l: box.left - o.left, r: box.right - o.left, y: Math.min(box.bottom - 6, Math.max(box.top + 6, (s.top + z.bottom) / 2)) - o.top };
      };
      const a = spot(from), b = spot(to), beside = b.l > a.r - 5;
      line.setAttribute("d", beside ? `M${a.r - 8} ${a.y}C${a.r + 26} ${a.y} ${b.l - 26} ${b.y} ${b.l + 4} ${b.y}` : `M${a.r - 9} ${a.y}L${b.r - 9} ${b.y}`);
      end.setAttribute("cx", String(beside ? b.l + 4 : b.r - 9));
      end.setAttribute("cy", String(b.y));
    };
    wire.current!.setAttribute("visibility", two ? "visible" : "hidden");
    join();
    line.classList.remove("run");
    if (two && !calm) { line.style.setProperty("--n", String(line.getTotalLength())); void line.getBoundingClientRect(); line.classList.add("run"); }
    const still = () => { line.classList.remove("run"); join(); };
    const boxes = names.map(pre), size = new ResizeObserver(join);
    // not at once: setting scrollTop above also sends a scroll event
    const timer = setTimeout(() => boxes.forEach((b) => b.addEventListener("scroll", still, { passive: true })), 700);
    size.observe(el);
    return () => { clearTimeout(timer); size.disconnect(); boxes.forEach((b) => b.removeEventListener("scroll", still)); };
  }, [step, only, near, calm]);

  const keys = (e: KeyboardEvent) => {
    if ((e.target as HTMLElement).closest(".scroll, pre")) return;
    if (e.key === "ArrowRight" && at < last) { e.preventDefault(); setPlaying(false); show(at + 1); }
    if (e.key === "ArrowLeft" && at > 0) { e.preventDefault(); setPlaying(false); show(at - 1); }
  };
  return (
    <figure className="viz walk" id={`pic-${data.id}`} data-walk={data.id} data-at={at} onKeyDown={keys}>
      <figcaption>{data.title}</figcaption>
      <FileMap data={data} on={ids} call={only ? null : step.at} label={x.fileMap} scroll={x.scroll} pick={(id) => { setPlaying(false); setNear(null); setOnly(only === id ? null : id); }} />
      <div ref={stage} className={ids.length > 1 ? "stage two" : "stage"}>
        {data.files.map((f) => (
          <section key={f.id} className="pane" data-file={f.id} hidden={!ids.includes(f.id)} style={{ order: ids.indexOf(f.id) }}>
            <header><b>{f.name}</b> <span>{f.role}</span>{links[f.id] ? <SiteLink href={`${links[f.id]}#L${(!only && step.at.find((a) => a.file === f.id)?.lines[0]) || f.first}`}>{x.openFile}</SiteLink> : <em>{x.example}</em>}</header>
            <Code file={f} at={only ? [] : step.at} near={only ? null : near} />
          </section>
        ))}
        <svg ref={wire} className="wire" aria-hidden="true"><path /><circle r="5" /></svg>
      </div>
      <div className="say">
        <p aria-live="polite">{only ? x.onlyFile : step.text}</p>
        {!only && step.now && <div className="data"><b>{x.valuesNow}</b><pre>{step.now}</pre></div>}
        <div className="ctl">
          <button type="button" className="main" onClick={() => { if (!playing) show(at >= last ? 0 : at); setPlaying(!playing); }}>{playing ? x.pause : at >= last ? x.again : x.play}</button>
          <button type="button" disabled={at < 1} onClick={() => { setPlaying(false); show(at - 1); }}>{x.back}</button>
          <button type="button" disabled={at >= last} onClick={() => { setPlaying(false); show(at + 1); }}>{x.next}</button>
          <span className="count">{fill(x.step, { a: at + 1, b: data.steps.length })}</span>
        </div>
        <Dots count={data.steps.length} at={at} label={x.step} go={(i) => { setPlaying(false); show(i); }} />
      </div>
    </figure>
  );
}

function Code({ file, at, near }: { file: WalkFile; at: WalkStep["at"]; near: number | null }) {
  const from = new Set(at[0]?.file === file.id ? at[0].lines : []), to = new Set(at.slice(1).filter((a) => a.file === file.id).flatMap((a) => a.lines));
  const all = file.blocks.flatMap((b) => b.lines), hot = all.flatMap((l, i) => (from.has(l.no) || to.has(l.no) ? [i] : []));
  const kept = (i: number) => near === null || !hot.length || hot.some((k) => Math.abs(k - i) <= near);
  const place = new Map(all.map((l, i) => [l, i])), shown = all.filter((_, i) => kept(i));
  const cuts = new Set(near === null ? [] : shown.filter((l, i) => i > 0 && l.no !== shown[i - 1]!.no + 1));
  return (
    <pre className="code-in" tabIndex={0}>
      {file.blocks.map((b, n) => (
        <span key={n} className="block">
          {b.gap && near === null && <span className="gap">⋯</span>}
          {b.lines.map((l) => {
            if (!kept(place.get(l)!)) return null;
            const cls = `line${from.has(l.no) ? " hot from" : ""}${to.has(l.no) ? " hot to" : ""}${cuts.has(l) ? " cut" : ""}`;
            return <span key={l.no} className={cls} data-l={l.no} style={l.pad ? { "--i": l.pad } : undefined} dangerouslySetInnerHTML={{ __html: l.html }} />;
          })}
        </span>
      ))}
    </pre>
  );
}

const wide = (t: string) => [...t].reduce((n, c) => n + (c >= "\u0980" && c <= "\u09ff" ? (/\p{M}/u.test(c) ? 0.4 : 1.15) : 1), 0);

/** Every file is a box, every call is an arrow. */
function FileMap({ data, on, call, label, scroll, pick }: { data: Walk; on: string[]; call: WalkStep["at"] | null; label: string; scroll: string; pick: (id: string) => void }) {
  const area = useRef<HTMLDivElement>(null);
  const m = useMemo(() => {
    const order = data.files.map((f) => f.id), gap = 34, h = 50;
    const w = Math.max(132, ...data.files.map((f) => Math.max(f.name.length * 8.1, wide(f.role) * 6.9) + 22));
    const keys = [...new Set(data.steps.flatMap(({ at: [a, b] }) => (a && b && a.file !== b.file ? [`${a.file}>${b.file}`] : [])))];
    const pairs = keys.map((key) => { const [a = 0, b = 0] = key.split(">").map((k) => order.indexOf(k)); return { key, a, b, far: Math.abs(a - b) }; });
    const room = (test: (p: (typeof pairs)[number]) => boolean) => Math.max(0, ...pairs.filter((p) => p.far > 1 && test(p)).map((p) => 12 + p.far * 13));
    const top = 6 + room((p) => p.b > p.a), left = (i: number) => 4 + i * (w + gap);
    const arrows = pairs.map(({ key, a, b, far }) => {
      const right = b > a, y = top + h / 2 + (right ? -8 : 8), x1 = left(a), x2 = left(b), up = top - far * 13 - 4, down = top + h + far * 13 + 4;
      const d = far === 1 ? (right ? `M${x1 + w} ${y}L${x2 - 7} ${y}` : `M${x1} ${y}L${x2 + w + 7} ${y}`)
        : right ? `M${x1 + w * 0.62} ${top}C${x1 + w * 0.62} ${up} ${x2 + w * 0.38} ${up} ${x2 + w * 0.38} ${top - 6}`
          : `M${x1 + w * 0.38} ${top + h}C${x1 + w * 0.38} ${down} ${x2 + w * 0.62} ${down} ${x2 + w * 0.62} ${top + h + 6}`;
      return { key, d };
    });
    return { w, h, top, left, arrows, width: data.files.length * (w + gap) - gap + 8, height: top + h + room((p) => p.b < p.a) + 8 };
  }, [data]);
  const last = data.files.findIndex((f) => f.id === on.at(-1));
  useEffect(() => {
    const el = area.current, svg = el?.querySelector("svg");
    if (!el || !svg || el.scrollWidth <= el.clientWidth + 4) return;
    el.scrollTo({ left: ((m.left(last) + m.w / 2) * svg.getBoundingClientRect().width) / m.width - el.clientWidth / 2 });
  }, [last, m]);
  const now = call?.[1] && call[0] ? `${call[0].file}>${call[1].file}` : "", arrow = `wa-${data.id}`;
  return (
    <div ref={area} className="scroll map" tabIndex={0} role="region" aria-label={scroll}>
      <svg viewBox={`0 0 ${m.width} ${m.height}`} style={{ "--w": `${m.width}px`, minWidth: Math.max(Math.min(m.width, 730), Math.round(m.width * 0.8)) }} role="group" aria-label={label} className="on seen">
        <defs><marker id={arrow} viewBox="0 0 10 10" refX="6" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 5L0 10z" /></marker></defs>
        {m.arrows.map((a) => <path key={a.key} d={a.d} className={a.key === now ? "edge hot" : "edge"} markerEnd={`url(#${arrow})`} />)}
        {data.files.map((f, i) => (
          <g key={f.id} className={on.includes(f.id) ? "node k-program hot" : "node k-program"} tabIndex={0} role="button" aria-label={`${f.name}: ${f.role}`} onClick={() => pick(f.id)}
            onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(f.id); } }}>
            <rect x={m.left(i)} y={m.top} width={m.w} height={m.h} rx="7" />
            <text x={m.left(i) + m.w / 2} y={m.top + 21} className="mono">{f.name}</text>
            <text x={m.left(i) + m.w / 2} y={m.top + 39} className="sub">{f.role}</text>
          </g>
        ))}
      </svg>
    </div>
  );
}
