"use client";
import { useEffect, useState } from "react";

/** The headings of a page. The one you are reading is marked. */
export function OnThisPage({ heads, label }: { heads: { id: string; text: string }[]; label: string }) {
  const [now, setNow] = useState("");
  useEffect(() => {
    const all = heads.map((h) => document.getElementById(h.id)).filter((e) => e !== null);
    let frame = 0;
    const look = () => { frame = 0; setNow(all.findLast((e) => e.getBoundingClientRect().top < 140)?.id ?? ""); };
    const later = () => { frame ||= requestAnimationFrame(look); };
    later();
    addEventListener("scroll", later, { passive: true });
    return () => { removeEventListener("scroll", later); cancelAnimationFrame(frame); };
  }, [heads]);
  if (heads.length < 3) return null;
  return <nav className="onpage" aria-label={label}><b>{label}</b><ul>{heads.map((h) => <li key={h.id}><a href={`#${h.id}`} aria-current={h.id === now ? "true" : undefined}>{h.text}</a></li>)}</ul></nav>;
}
