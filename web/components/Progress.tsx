"use client";
import { useDone } from "./browser";
import { SiteLink } from "./SiteLink";

export function DoneButton({ id, no, yes }: { id: string; no: string; yes: string }) {
  const { list, toggle } = useDone(), is = list.includes(id);
  return <button type="button" className={is ? "btn done is" : "btn done"} aria-pressed={is} onClick={() => toggle(id)}>{is ? yes : no}</button>;
}

type Stop = { key: string; title: string; href: string };
/** Leads to the first page of the beginner's road that is not finished. */
export function ContinueLink({ way, first, label }: { way: Stop[]; first: { href: string; title: string }; label: string }) {
  const { list } = useDone(), next = list.length ? way.find((p) => !list.includes(p.key)) : undefined;
  return <SiteLink className="btn" href={next?.href ?? first.href}>{next ? `${label} ${next.title}` : first.title}</SiteLink>;
}

export function Stops({ pages }: { pages: Stop[] }) {
  const { list } = useDone();
  return <ol>{pages.map((p) => <li key={p.key} className={list.includes(p.key) ? "done" : undefined}><SiteLink href={p.href}>{p.title}</SiteLink></li>)}</ol>;
}
