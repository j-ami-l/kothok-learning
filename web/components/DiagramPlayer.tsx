"use client";
import { useEffect, useMemo, useRef, useState, type KeyboardEvent, type ReactNode } from "react";
import type { Diagram } from "@/lib/diagram";
import { fill, type Texts } from "@/lib/i18n";
import { useCalm } from "./browser";

const SPEEDS = [0.5, 1, 2];
type State = { story: number; at: number; playing: boolean; move: boolean };

export function DiagramPlayer({ data, x, children }: { data: Diagram; x: Texts; children?: ReactNode }) {
  const [state, setState] = useState<State>({ story: 0, at: -1, playing: false, move: false });
  const [hop, setHop] = useState(0), [speed, setSpeed] = useState(1), [seen, setSeen] = useState(false);
  const calm = useCalm();
  const figure = useRef<HTMLElement>(null), scroll = useRef<HTMLDivElement>(null), dot = useRef<SVGGElement>(null);
  const paths = useRef<(SVGPathElement | null)[]>([]), trail = useRef<SVGPathElement>(null);
  const steps = data.stories[state.story]!.steps, step = steps[state.at], last = steps.length - 1;
  const speedNow = useRef(speed);
  useEffect(() => { speedNow.current = speed; }, [speed]);

  // The boxes appear one after the other when the picture comes into view
  useEffect(() => {
    if (!figure.current) return;
    const watch = new IntersectionObserver(([e]) => { if (e?.isIntersecting) { setSeen(true); watch.disconnect(); } }, { threshold: 0.15 });
    watch.observe(figure.current);
    return () => watch.disconnect();
  }, []);

  useEffect(() => {
    if (!step) return;
    let alive = true, frame = 0, timer: ReturnType<typeof setTimeout> | undefined;
    const hide = () => { dot.current?.setAttribute("visibility", "hidden"); trail.current?.setAttribute("visibility", "hidden"); };
    // on a small screen, bring the active boxes into view
    const area = scroll.current, goal = data.boxes.find((b) => b.id === step.boxes.at(-1)), svg = area?.querySelector("svg");
    if (area && goal && svg && area.scrollWidth > area.clientWidth + 4) {
      const scale = svg.getBoundingClientRect().width / data.width;
      area.scrollTo({ left: (goal.x + goal.w / 2) * scale - area.clientWidth / 2, behavior: calm ? "auto" : "smooth" });
    }
    const travel = (line: number, dir: 1 | -1) => new Promise<void>((done) => {
      const p = paths.current[line], t = trail.current;
      if (!p || !t) return done();
      const len = p.getTotalLength(), ms = Math.min(1100, 350 + len * 1.6) / speedNow.current, start = performance.now(), tail = Math.min(70, len * 0.6);
      t.setAttribute("d", p.getAttribute("d") ?? "");
      const draw = (now: number) => {
        if (!alive) return;
        const k = Math.min(1, Math.max(0, (now - start) / ms)), q = k * k * (3 - 2 * k), way = len * (dir > 0 ? q : 1 - q), pt = p.getPointAtLength(way);
        dot.current?.setAttribute("transform", `translate(${pt.x} ${pt.y})`);
        dot.current?.setAttribute("visibility", "visible");
        const from = dir > 0 ? Math.max(0, way - tail) : way, to = dir > 0 ? way : Math.min(len, way + tail);
        t.setAttribute("stroke-dasharray", `0 ${from} ${to - from} ${len}`);
        t.setAttribute("visibility", "visible");
        if (k < 1) frame = requestAnimationFrame(draw); else done();
      };
      frame = requestAnimationFrame(draw);
    });
    void (async () => {
      if (state.move && !calm) for (const [i, [line, dir]] of step.lines.entries()) {
        await travel(line, dir);
        if (!alive) return;
        setHop(i + 1);
      } else setHop(step.lines.length);
      hide();
      if (!state.playing) return;
      timer = setTimeout(() => {
        if (!alive) return;
        if (state.at < last) { setHop(0); setState({ ...state, at: state.at + 1, move: true }); } else setState({ ...state, playing: false, move: false });
      }, (900 + step.text.length * 38) / speedNow.current);
    })();
    return () => { alive = false; cancelAnimationFrame(frame); clearTimeout(timer); hide(); };
  }, [state, step, calm, data, last]);

  const go = (at: number, playing = false, story = state.story) => { setHop(0); setState({ story, at, playing, move: at >= 0 }); };
  const play = () => (state.playing ? setState({ ...state, playing: false, move: false }) : go(state.at >= last ? 0 : state.at + 1, true));
  const keys = (e: KeyboardEvent) => {
    if ((e.target as HTMLElement).closest("select, .scroll")) return;
    if (e.key === "ArrowRight" && state.at < last) { e.preventDefault(); go(state.at + 1); }
    if (e.key === "ArrowLeft" && state.at >= 0) { e.preventDefault(); go(state.at - 1); }
  };

  // What is lit while the dot is on its way: the lines so far, and the boxes it has reached
  const hot = useMemo(() => {
    const lines = new Set<number>(), boxes = new Set<string>(), later = new Set<string>();
    step?.lines.forEach(([line, dir], i) => {
      const [from, to] = data.lines[line]!.ends, [a, b] = dir > 0 ? [from, to] : [to, from];
      if (i <= hop) lines.add(line);
      (i <= hop ? boxes : later).add(a);
      (i < hop ? boxes : later).add(b);
    });
    step?.boxes.forEach((b) => { if (!later.has(b)) boxes.add(b); });
    return { lines, boxes };
  }, [data, step, hop]);
  const kinds = [...new Set(data.boxes.map((b) => b.kind))], arrow = `arrow-${data.id}`;
  return (
    <figure ref={figure} className="viz flow" id={`pic-${data.id}`} onKeyDown={keys}>
      <figcaption>{data.title}</figcaption>
      {data.stories.length > 1 && <div className="tabs">{data.stories.map((s, i) => <button key={i} type="button" aria-pressed={i === state.story} onClick={() => go(0, false, i)}>{s.name}</button>)}</div>}
      <div ref={scroll} className="scroll" tabIndex={0} role="region" aria-label={x.scroll}>
        <svg viewBox={`0 0 ${Math.round(data.width)} ${Math.round(data.height)}`} style={{ "--w": `${Math.round(data.width)}px` }} role="img" aria-label={data.title} className={`${step ? "on" : ""} ${seen ? "seen" : ""}`}>
          <defs><marker id={arrow} viewBox="0 0 8 8" refX="7" refY="4" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 .8 7 4 0 7.2z" /></marker></defs>
          {data.talk && data.boxes.map((b) => <line key={b.id} className="life" x1={b.x + b.w / 2} x2={b.x + b.w / 2} y1="56" y2={data.height - 8} />)}
          {data.lines.map((l, i) => <path key={i} ref={(p) => { paths.current[i] = p; }} className={hot.lines.has(i) ? "edge hot" : "edge"} d={l.d} markerEnd={`url(#${arrow})`} />)}
          <path ref={trail} className="trail" visibility="hidden" />
          {data.lines.map((l, i) => l.label && <text key={i} className={`elabel${l.left ? " left" : ""}${hot.lines.has(i) ? " hot" : ""}`} x={l.lx} y={l.ly}>{l.label}</text>)}
          {data.boxes.map((b, i) => (
            <g key={b.id} transform={`translate(${b.x} ${b.y})`}>
              <g className={`node k-${b.kind}${hot.boxes.has(b.id) ? " hot" : ""}`} style={{ "--n": i }}>
                <rect width={b.w} height={b.h} rx="9" />
                <text x={b.w / 2} y={b.b ? b.h / 2 - 3 : b.h / 2 + 5}>{b.a}</text>
                {b.b && <text className="sub" x={b.w / 2} y={b.h / 2 + 15}>{b.b}</text>}
              </g>
            </g>
          ))}
          <g ref={dot} className="packet" visibility="hidden"><circle className="halo" r="13" /><circle r="7" /></g>
        </svg>
      </div>
      <div className="say">
        <p aria-live="polite">{step ? step.text : x.press}</p>
        <div className="ctl">
          <button type="button" className="main" onClick={play}>{state.playing ? x.pause : state.at >= last ? x.again : x.play}</button>
          <button type="button" disabled={state.at < 0} onClick={() => go(state.at - 1)}>{x.back}</button>
          <button type="button" disabled={state.at >= last} onClick={() => go(state.at + 1)}>{x.next}</button>
          <span className="count">{step ? fill(x.step, { a: state.at + 1, b: steps.length }) : steps.length > 1 ? fill(x.steps, { a: steps.length }) : x.oneStep}</span>
          <label className="speed">{x.speed} <select value={speed} onChange={(e) => setSpeed(Number(e.target.value))}>{SPEEDS.map((s) => <option key={s} value={s}>{s}×</option>)}</select></label>
        </div>
        <Dots count={steps.length} at={state.at} label={x.step} go={go} />
      </div>
      <div className="legend">{(Object.keys(x.kinds) as (keyof Texts["kinds"])[]).filter((k) => kinds.includes(k)).map((k) => <span key={k} className={`k-${k}`}>{x.kinds[k]}</span>)}</div>
      {children}
    </figure>
  );
}

/** One small mark per step. Click a mark to jump there. */
export function Dots({ count, at, label, go }: { count: number; at: number; label: string; go: (i: number) => void }) {
  if (count < 2) return null;
  return <div className="marks">{Array.from({ length: count }, (_, i) => <button key={i} type="button" className={i < at ? "past" : undefined} aria-current={i === at ? "step" : undefined} aria-label={fill(label, { a: i + 1, b: count })} onClick={() => go(i)} />)}</div>;
}
