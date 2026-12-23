"use client";
/** Remembers the lesson you came from, so that a file page can bring you back to the same place. */
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { store } from "./browser";
import { SiteLink } from "./SiteLink";

type From = { url: string; title: string; y: number; steps: Record<string, number> };
const isFile = (path: string) => /^\/(en|bn)\/files\/./.test(path);
const bare = (path: string) => path.replace(process.env.NEXT_PUBLIC_BASE_PATH || "\0", "");
const readFrom = () => store.get<From | null>("from", null, "sessionStorage") ?? store.get<From | null>("from", null);

export function savedStep(walk: string) {
  const back = store.get<From | null>("return", null, "sessionStorage");
  return back?.url === bare(location.pathname) ? (back.steps[walk] ?? 0) : 0;
}

/** Sits in the layout and listens for clicks on links to files. */
export function Wayback() {
  const path = usePathname();
  useEffect(() => {
    const remember = (e: MouseEvent) => {
      const a = (e.target as Element).closest?.<HTMLAnchorElement>("a[href]");
      if (!a || a.origin !== location.origin || !isFile(bare(a.pathname)) || isFile(path)) return;
      const steps: From["steps"] = {};
      document.querySelectorAll<HTMLElement>("[data-walk]").forEach((f) => { steps[f.dataset.walk!] = Number(f.dataset.at); });
      const from: From = { url: path, title: document.querySelector("main h1")?.textContent?.trim() ?? "", y: scrollY, steps };
      store.set("from", from, "sessionStorage");
      store.set("from", from); // a new tab has its own session
    };
    addEventListener("click", remember, true);
    addEventListener("auxclick", remember, true);
    return () => { removeEventListener("click", remember, true); removeEventListener("auxclick", remember, true); };
  }, [path]);
  useEffect(() => {
    const back = store.get<From | null>("return", null, "sessionStorage");
    if (back?.url !== path) return;
    const timer = setTimeout(() => { scrollTo({ top: back.y, behavior: "instant" }); store.drop("return", "sessionStorage"); }, 60);
    return () => clearTimeout(timer);
  }, [path]);
  return null;
}

export function BackLink({ label, all, allHref }: { label: string; all: string; allHref: string }) {
  const [from, setFrom] = useState<From | null>(null), router = useRouter();
  useEffect(() => { queueMicrotask(() => setFrom(readFrom())); }, []);
  return (
    <div className="goback">
      {from && <SiteLink className="btn" href={from.url} scroll={false} onClick={(e) => {
        if (e.metaKey || e.ctrlKey || e.shiftKey) return;
        e.preventDefault();
        store.set("return", from, "sessionStorage");
        router.push(from.url, { scroll: false });
      }}>{label}{from.title}</SiteLink>}
      <SiteLink className={from ? undefined : "btn"} href={allHref}>{all}</SiteLink>
    </div>
  );
}
