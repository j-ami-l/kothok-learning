/** Diagrams: content/diagrams/*.yaml says what is connected, this file finds the places and draws the lines. */
import { readdirSync } from "node:fs";
import path from "node:path";
import { pick, type Lang, type Two } from "./i18n";
import { CONTENT, memo, problem, readYaml } from "./source";

export type BoxKind = "knowledge" | "people" | "program" | "ai" | "good" | "stop";
type Route = "up" | "down" | "right" | "z" | "hv" | "vh" | "tb";
type Source = {
  title: Two;
  kind?: "talk"; // boxes stand side by side, messages go down the page
  boxes: Record<string, { label: Two; note?: Two; kind: BoxKind; at?: [number, number] }>;
  lines?: { from: string; to: string; route?: Route; label?: Two }[];
  stories: { name?: Two; steps: { path: string; text: Two; say?: Two }[] }[];
};
export type Box = { id: string; x: number; y: number; w: number; h: number; kind: BoxKind; a: string; b: string };
export type Line = { ends: [string, string]; d: string; label: string; lx: number; ly: number; left?: boolean };
export type Step = { lines: [number, 1 | -1][]; boxes: string[]; text: string };
export type Diagram = { id: string; title: string; width: number; height: number; talk: boolean; boxes: Box[]; lines: Line[]; stories: { name: string; steps: Step[] }[] };

const W = 164, H = 58, ROW = 108;
type Point = [number, number];
type Side = "L" | "R" | "T" | "B";

export const diagramIds = memo(() => readdirSync(path.join(CONTENT, "diagrams")).map((f) => f.replace(".yaml", "")).sort());

/** About how wide a text is. Bangla signs above and below a letter need no room. */
export function wide(text: string, px: number) {
  let n = 0;
  for (const c of text) n += c < "\u0980" || c > "\u09ff" ? 1 : /\p{Mn}/u.test(c) ? 0 : /\p{Mc}/u.test(c) ? 0.5 : 1.15;
  return n * px;
}

function rounded(pts: Point[], r = 10) {
  const f = (p: Point) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`;
  let d = `M${f(pts[0]!)}`;
  for (let i = 1; i < pts.length - 1; i++) {
    const p = pts[i - 1]!, q = pts[i]!, s = pts[i + 1]!;
    const l1 = Math.abs(q[0] - p[0]) + Math.abs(q[1] - p[1]), l2 = Math.abs(s[0] - q[0]) + Math.abs(s[1] - q[1]);
    const k = Math.min(r, l1 / 2, l2 / 2);
    if (k < 1) { d += `L${f(q)}`; continue; }
    const a: Point = [q[0] - ((q[0] - p[0]) / l1) * k, q[1] - ((q[1] - p[1]) / l1) * k];
    const b: Point = [q[0] + ((s[0] - q[0]) / l2) * k, q[1] + ((s[1] - q[1]) / l2) * k];
    d += `L${f(a)}Q${f(q)} ${f(b)}`;
  }
  return d + `L${f(pts.at(-1)!)}`;
}

function readStep(id: string, src: Source, raw: string): Omit<Step, "text"> {
  const lines: Step["lines"] = [], boxes: string[] = [];
  const known = (n: string) => { if (!src.boxes[n]) problem(`diagram ${id}: unknown box ${n}`); return n; };
  for (const part of raw.replace(/\s*>\s*/g, ">").split(/\s+/)) {
    if (part.startsWith("+")) { boxes.push(known(part.slice(1))); continue; }
    const ids = part.split(">").map(known);
    boxes.push(...ids);
    for (let i = 1; i < ids.length; i++) {
      const [a, b] = [ids[i - 1], ids[i]];
      const there = (src.lines ?? []).findIndex((l) => l.from === a && l.to === b);
      const back = (src.lines ?? []).findIndex((l) => l.from === b && l.to === a);
      if (there >= 0) lines.push([there, 1]);
      else if (back >= 0) lines.push([back, -1]);
      else problem(`diagram ${id}: no line ${a} > ${b}`);
    }
  }
  return { lines, boxes };
}

function drawFlow(id: string, src: Source, lang: Lang): Diagram {
  const E = (src.lines ?? []).map((l) => ({ ...l, route: l.route as string | undefined, text: pick(l.label, lang), sides: ["R", "L"] as [Side, Side] }));
  const around = (r?: string) => r === "up" || r === "down";
  const gap = Math.max(56, ...E.filter((e) => e.text && !around(e.route)).map((e) => wide(e.text, 6.6) + 22));
  const pitch = W + gap, top = E.some((e) => around(e.route)) ? 34 : 16;
  const N = new Map(Object.entries(src.boxes).map(([key, b]) => {
    const [c, r] = b.at ?? [0, 0];
    const box = { id: key, c, r, x: 16 + c * pitch, y: top + r * ROW, w: W, h: H, kind: b.kind, a: pick(b.label, lang), b: pick(b.note, lang) };
    if (wide(box.a, 7.9) > W - 10 || wide(box.b, 6.3) > W - 10) problem(`diagram ${id} (${lang}): text too long: ${box.a} / ${box.b}`);
    return [key, box] as const;
  }));
  const at = (key: string) => N.get(key) ?? [...N.values()][0]!;
  // which side does each line use
  for (const e of E) {
    const a = at(e.from), b = at(e.to), r = e.route, dc = b.c - a.c, dr = b.r - a.r;
    if (around(r)) e.sides = r === "up" ? ["T", "T"] : ["B", "B"];
    else if (r === "right") e.sides = dc ? ["R", "L"] : ["R", "R"];
    else if (dr === 0) {
      e.sides = dc > 0 ? ["R", "L"] : ["L", "R"];
      const between = [...N.values()].some((n) => n !== a && n !== b && n.r === a.r && Math.min(a.c, b.c) < n.c && n.c < Math.max(a.c, b.c));
      if (between) { e.sides = ["B", "B"]; e.route = "down"; }
    } else if ((Math.abs(dc) < 1 && r !== "z") || r === "tb") e.sides = dr > 0 ? ["B", "T"] : ["T", "B"];
    else if (r === "hv") e.sides = [dc > 0 ? "R" : "L", dr > 0 ? "T" : "B"];
    else if (r === "vh") e.sides = [dr > 0 ? "B" : "T", dc > 0 ? "L" : "R"];
    else e.sides = dc > 0 ? ["R", "L"] : ["L", "R"];
  }
  const ports = new Map<string, { sort: number; i: number; end: 0 | 1 }[]>();
  E.forEach((e, i) => ([[0, e.from, e.to], [1, e.to, e.from]] as const).forEach(([end, me, other]) => {
    const key = `${me} ${e.sides[end]}`, o = at(other);
    ports.set(key, [...(ports.get(key) ?? []), { sort: "TB".includes(e.sides[end]) ? o.c : o.r, i, end }]);
  }));
  const pos = new Map<string, Point>();
  for (const [key, list] of ports) {
    const [me, side] = key.split(" ") as [string, Side], n = at(me);
    list.sort((a, b) => a.sort - b.sort || a.i - b.i || a.end - b.end);
    const flat = side === "T" || side === "B";
    const space = Math.min(flat ? 30 : 16, ((flat ? W : H) - 16) / Math.max(1, list.length));
    list.forEach(({ i, end }, k) => {
      const off = (k - (list.length - 1) / 2) * space;
      pos.set(`${i} ${end}`, { L: [n.x, n.y + H / 2 + off], R: [n.x + W, n.y + H / 2 + off], T: [n.x + W / 2 + off, n.y], B: [n.x + W / 2 + off, n.y + H] }[side] as Point);
    });
  }
  const count = (i: number, end: 0 | 1) => { const e = E[i]!; return ports.get(`${end ? e.to : e.from} ${e.sides[end]}`)!.length; };
  // a straight line stays straight
  E.forEach((e, i) => {
    const s = pos.get(`${i} 0`)!, t = pos.get(`${i} 1`)!, pair = [...e.sides].sort().join("");
    const first = count(i, 1) < count(i, 0);
    if (pair === "LR" && at(e.from).r === at(e.to).r) { const y = first ? s[1] : t[1]; s[1] = y; t[1] = y; }
    if (pair === "BT" && at(e.from).c === at(e.to).c) { const x = first ? s[0] : t[0]; s[0] = x; t[0] = x; }
  });
  const lanes = new Map<string, number>();
  const lane = (key: string) => { const k = (lanes.get(key) ?? 0) + 1; lanes.set(key, k); return k; };
  const taken: { box: [number, number, number, number]; name: string }[] = [];
  const lines = E.map((e, i): Line => {
    const s = pos.get(`${i} 0`)!, t = pos.get(`${i} 1`)!, [sa, sb] = e.sides, side = (x: Side) => x === "L" || x === "R";
    let pts: Point[];
    if (around(e.route)) {
      const k = lane(e.route!), y = e.route === "up" ? Math.min(s[1], t[1]) - 6 - 9 * k : Math.max(s[1], t[1]) + 6 + 9 * k;
      pts = [s, [s[0], y], [t[0], y], t];
    } else if (side(sa) && side(sb) && s[1] !== t[1]) {
      let x: number;
      if (sa === sb) x = Math.max(s[0], t[0]) + 20;
      else {
        const k = lane(`${Math.round(t[0])} ${sb}`), dir = sb === "L" ? -1 : 1;
        x = t[0] + dir * (e.text ? gap / 2 : 14 + ((k * 9) % Math.trunc(gap - 24)));
      }
      pts = [s, [x, s[1]], [x, t[1]], t];
    } else if (side(sa) && !side(sb)) pts = [s, [t[0], s[1]], t];
    else if (!side(sa) && side(sb)) pts = [s, [s[0], t[1]], t];
    else if (s[0] !== t[0] && s[1] !== t[1]) {
      const k = lane(`${e.to} tb`), n = e.route === "tb" ? count(i, 1) : 1, y = (s[1] + t[1]) / 2 + (k - (n + 1) / 2) * 11;
      pts = [s, [s[0], y], [t[0], y], t];
    } else pts = [s, t];
    const legs = pts.slice(1).map((q, k) => [pts[k]!, q] as const);
    for (const [p, q] of legs) for (const n of N.values()) {
      if (n.id !== e.from && n.id !== e.to && Math.max(p[0], q[0]) > n.x + 1 && Math.min(p[0], q[0]) < n.x + W - 1 && Math.max(p[1], q[1]) > n.y + 1 && Math.min(p[1], q[1]) < n.y + H - 1)
        problem(`diagram ${id} (${lang}): line ${e.from} > ${e.to} runs through box ${n.id}`);
    }
    const size = (l: readonly [Point, Point]) => Math.abs(l[0][0] - l[1][0]) + Math.abs(l[0][1] - l[1][1]);
    const [p, q] = legs.reduce((a, b) => (size(b) > size(a) ? b : a));
    const lx = (p[0] + q[0]) / 2, ly = (p[1] + q[1]) / 2;
    if (e.text) {
      const w = wide(e.text, 6.6), box: [number, number, number, number] = [lx - w / 2, ly - 8, lx + w / 2, ly + 8];
      const hits = (o: [number, number, number, number]) => box[2] > o[0] && box[0] < o[2] && box[3] > o[1] && box[1] < o[3];
      for (const n of N.values()) if (hits([n.x, n.y, n.x + W, n.y + H])) problem(`diagram ${id} (${lang}): label "${e.text}" covers box ${n.id}`);
      for (const o of taken) if (hits(o.box)) problem(`diagram ${id} (${lang}): labels "${e.text}" and "${o.name}" overlap`);
      taken.push({ box, name: e.text });
    }
    return { ends: [e.from, e.to], d: rounded(pts), label: e.text, lx, ly: ly + 4 };
  });
  const boxes = [...N.values()].map(({ id: key, x, y, w, h, kind, a, b }) => ({ id: key, x, y, w, h, kind, a, b }));
  return {
    id, title: pick(src.title, lang), talk: false, boxes, lines,
    width: 16 + Math.max(...boxes.map((n) => n.x + W)), height: top + Math.max(...boxes.map((n) => n.y + H)),
    stories: src.stories.map((s) => ({ name: pick(s.name, lang), steps: s.steps.map((x) => ({ ...readStep(id, src, x.path), text: pick(x.text, lang) })) })),
  };
}

function drawTalk(id: string, src: Source, lang: Lang): Diagram {
  const keys = Object.keys(src.boxes), gap = keys.length === 3 ? 290 : 236, top = 62, row = 46;
  const x = (key: string) => 100 + keys.indexOf(key) * gap;
  const lines: Line[] = [];
  let extra = 0;
  const stories = src.stories.map((s) => ({
    name: pick(s.name, lang),
    steps: s.steps.map((step): Step => {
      const [a = "", b = ""] = step.path.split(">").map((p) => p.trim());
      for (const n of [a, b]) if (!src.boxes[n]) problem(`diagram ${id}: unknown box ${n}`);
      const y = top + row * lines.length + 34, label = pick(step.say, lang), k = x(b) > x(a) ? -1 : 1;
      if (a === b) {
        lines.push({ ends: [a, b], d: `M${x(a)} ${y - 12}h26v14h-22`, label, lx: x(a) + 34, ly: y, left: true });
        if (a === keys.at(-1)) extra = Math.max(extra, wide(label, 6.6) - 50); // room at the right edge
      } else lines.push({ ends: [a, b], d: `M${x(a) - k * 4} ${y}L${x(b) + k * 4} ${y}`, label, lx: (x(a) + x(b)) / 2, ly: y - 8 });
      return { lines: [[lines.length - 1, 1]], boxes: [a, b], text: pick(step.text, lang) };
    }),
  }));
  const boxes = keys.map((key): Box => ({ id: key, x: x(key) - 82, y: 6, w: 164, h: 44, kind: src.boxes[key]!.kind, a: pick(src.boxes[key]!.label, lang), b: "" }));
  return { id, title: pick(src.title, lang), talk: true, boxes, lines, stories, width: 200 + extra + gap * (keys.length - 1), height: top + row * lines.length + 24 };
}

export const diagram = memo((id: string, lang: Lang): Diagram => {
  const src = readYaml<Source>("diagrams", `${id}.yaml`);
  return (src.kind === "talk" ? drawTalk : drawFlow)(id, src, lang);
});
