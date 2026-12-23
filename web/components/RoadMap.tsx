"use client";
import { fill } from "@/lib/i18n";
import { useDone } from "./browser";
import { SiteLink } from "./SiteLink";

export type RoadStage = { no: number; title: string; can: string; stops: { key: string; title: string; href: string; how: string }[] };

/** The next page on the road, as one big button. */
export function NextPage({ stages, label, finished }: { stages: RoadStage[]; label: string; finished: { text: string; href: string } }) {
  const { list } = useDone(), next = stages.flatMap((s) => s.stops).find((p) => !list.includes(p.key));
  return <SiteLink className="btn nextpage" href={next?.href ?? finished.href}>{next ? <><small>{label}</small> {next.title} →</> : finished.text}</SiteLink>;
}

/** All stages from top to bottom. The stage you are in is open. */
export function RoadMap({ stages, x }: { stages: RoadStage[]; x: { can: string; here: string; of: string } }) {
  const { list } = useDone(), all = stages.map((s) => s.stops.filter((p) => list.includes(p.key)).length);
  const now = stages.findIndex((s, i) => all[i]! < s.stops.length), next = stages[now]?.stops.find((p) => !list.includes(p.key))?.key;
  return (
    <ol className="roadmap">{stages.map((s, i) => (
      <li key={s.no} className={all[i] === s.stops.length ? "done" : i === now ? "now" : undefined}>
        {/* the key makes the browser open the right stage again when you tick a page */}
        <details key={i === now ? "now" : "other"} open={i === now || undefined}>
          <summary><b>{s.title}</b>{i === now && <span className="youhere">{x.here}</span>}<span className="n">{fill(x.of, { a: all[i]!, b: s.stops.length })}</span><small>{x.can} {s.can}</small></summary>
          <ol>{s.stops.map((p, k) => (
            <li key={k} className={list.includes(p.key) ? "done" : i === now && p.key === next ? "upnext" : undefined}><SiteLink href={p.href}>{p.title}</SiteLink> <small>{p.how}</small></li>
          ))}</ol>
        </details>
      </li>
    ))}</ol>
  );
}
