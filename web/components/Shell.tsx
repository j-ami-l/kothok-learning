"use client";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { fill, type Lang, type Texts } from "@/lib/i18n";
import { useDone } from "./browser";
import { Search } from "./Search";
import { SiteLink } from "./SiteLink";
import { Wayback } from "./wayback";

export type MenuGroup = { title: string; countable: boolean; pages: { key: string; title: string; href: string }[] };

/** Header and menu. They stay while you move between pages; only the page itself changes. */
export function Shell({ lang, x, groups, startHref, labsHref }: { lang: Lang; x: Texts; groups: MenuGroup[]; startHref: string; labsHref: string }) {
  const path = usePathname(), [open, setOpen] = useState(false), [find, setFind] = useState(false);
  const other: Lang = lang === "en" ? "bn" : "en";
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.key === "/" && !/INPUT|TEXTAREA|SELECT/.test((e.target as Element).tagName)) { e.preventDefault(); setFind(true); }
      if (e.key === "Escape") setOpen(false);
    };
    addEventListener("keydown", key);
    return () => removeEventListener("keydown", key);
  }, []);
  const theme = () => {
    const root = document.documentElement, dark = root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    root.dataset.theme = dark ? "light" : "dark";
    try { localStorage.setItem("theme", root.dataset.theme); } catch { /* private window */ }
  };
  return (
    <>
      <header className="top">
        <button id="menu" type="button" aria-expanded={open} aria-controls="route" onClick={() => setOpen(!open)}>{x.menu}</button>
        <SiteLink className="brand" href={`/${lang}/`}><b lang="bn">কথক</b> <span>{x.site}</span></SiteLink>
        <SiteLink className="lang" href={path.replace(/^\/(en|bn)/, `/${other}`)} lang={other} hrefLang={other} scroll={false}>{x.otherLang}</SiteLink>
        <button type="button" onClick={() => setFind(true)}>{x.search} <kbd>/</kbd></button>
        <button type="button" aria-label={x.themeLabel} onClick={theme}>{x.theme}</button>
      </header>
      <Menu key={lang} {...{ lang, x, groups, path, open, startHref, labsHref }} close={() => setOpen(false)} />
      <Search lang={lang} x={x} open={find} close={() => setFind(false)} />
      <Wayback />
    </>
  );
}

function Menu({ lang, x, groups, path, open, startHref, labsHref, close }: { lang: Lang; x: Texts; groups: MenuGroup[]; path: string; open: boolean; startHref: string; labsHref: string; close: () => void }) {
  const { list } = useDone(), nav = useRef<HTMLElement>(null);
  const tops = [[startHref, x.startHere], [`/${lang}/pictures/`, x.pictures], [`/${lang}/files/`, x.files], [labsHref, x.labs]] as const;
  // open the part of this page and show its stop
  useEffect(() => {
    const here = nav.current?.querySelector<HTMLElement>("li.here"), box = nav.current;
    if (!here || !box) return;
    here.closest("details")!.open = true;
    const a = here.getBoundingClientRect(), b = box.getBoundingClientRect();
    if (a.top < b.top + 40 || a.bottom > b.bottom - 40) box.scrollTop += a.top - b.top - b.height / 2;
  }, [path, open]);
  return (
    <nav id="route" ref={nav} className={open ? "open" : undefined} aria-label={x.menuLabel} onClick={(e) => { if ((e.target as Element).closest("a")) close(); }}>
      <ul className="tops">{tops.map(([href, title]) => <li key={href}><SiteLink href={href} aria-current={path === href ? "page" : undefined}>{title}</SiteLink></li>)}</ul>
      {groups.map((g) => (
        <details key={g.title} open={g.pages.some((p) => p.href === path) || undefined}>
          <summary>{g.title}{g.countable && <span className="n">{fill(x.of, { a: g.pages.filter((p) => list.includes(p.key)).length, b: g.pages.length })}</span>}</summary>
          <ol>{g.pages.map((p) => (
            <li key={p.key} className={`${p.href === path ? "here" : ""} ${list.includes(p.key) ? "done" : ""}`}><SiteLink href={p.href} aria-current={p.href === path ? "page" : undefined}>{p.title}</SiteLink></li>
          ))}</ol>
        </details>
      ))}
    </nav>
  );
}
