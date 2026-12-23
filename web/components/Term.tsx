"use client";
import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from "react";
import { createPortal } from "react-dom";
import { SiteLink } from "./SiteLink";

/** A word from the glossary. Click it to see its short meaning. */
export function Term({ word, meaning, href, open, children }: { word: string; meaning: string; href: string; open: string; children: ReactNode }) {
  const [shown, setShown] = useState(false);
  const button = useRef<HTMLButtonElement>(null), box = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    if (!shown || !button.current || !box.current) return;
    const r = button.current.getBoundingClientRect(), b = box.current;
    b.style.left = `${Math.max(8, Math.min(r.left, innerWidth - b.offsetWidth - 8)) + scrollX}px`;
    b.style.top = `${r.bottom + scrollY + 6}px`;
  }, [shown]);
  useEffect(() => {
    if (!shown) return;
    const away = (e: Event) => { if (!box.current?.contains(e.target as Node) && !button.current?.contains(e.target as Node)) setShown(false); };
    const key = (e: KeyboardEvent) => { if (e.key === "Escape") { setShown(false); button.current?.focus(); } };
    addEventListener("pointerdown", away);
    addEventListener("keydown", key);
    return () => { removeEventListener("pointerdown", away); removeEventListener("keydown", key); };
  }, [shown]);
  return (
    <>
      <button ref={button} type="button" className="term" aria-expanded={shown} onClick={() => setShown(!shown)}>{children}</button>
      {shown && createPortal(
        <div ref={box} className="pop" role="status"><b>{word}</b><br />{meaning} {href && <SiteLink href={href} onClick={() => setShown(false)}>{open}</SiteLink>}</div>, document.body)}
    </>
  );
}
