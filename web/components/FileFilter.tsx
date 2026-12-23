"use client";
import { useState } from "react";
import { SiteLink } from "./SiteLink";

export type FileEntry = { path: string; href: string; note: string };
export function FileFilter({ areas, label, none }: { areas: { title: string; files: FileEntry[] }[]; label: string; none: string }) {
  const [text, setText] = useState(""), q = text.trim().toLowerCase();
  const shown = areas.map((a) => ({ ...a, files: a.files.filter((f) => f.path.toLowerCase().includes(q)) })).filter((a) => a.files.length);
  return (
    <>
      <input className="filter" type="search" value={text} onChange={(e) => setText(e.target.value)} placeholder={label} aria-label={label} />
      <div aria-live="polite">{!shown.length && <p>{none}</p>}</div>
      {shown.map((a) => <section key={a.title}><h2>{a.title}</h2><ul className="filelist">{a.files.map((f) => <li key={f.path}><SiteLink href={f.href}>{f.path.slice(a.title.length + 1) || f.path}</SiteLink> <small>{f.note}</small></li>)}</ul></section>)}
    </>
  );
}
