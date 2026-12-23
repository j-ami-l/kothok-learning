"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import type { Lang, Texts } from "@/lib/i18n";
import { SiteLink } from "./SiteLink";

export type Entry = { title: string; group: string; href: string; heads: string[]; text: string };

const count = (text: string, word: string) => text.split(word).length - 1;
/** Every word must be found. A hit in a title counts most, then headings, then the text. */
export function rank(entries: Entry[], query: string) {
  const words = query.normalize("NFC").toLowerCase().split(/\s+/).filter(Boolean);
  if (!words.length) return [];
  return entries.flatMap((e) => {
    const title = e.title.toLowerCase(), heads = e.heads.join(" ").toLowerCase(), text = e.text.toLowerCase();
    let score = 0;
    for (const w of words) {
      const s = (title.includes(w) ? 30 : 0) + (heads.includes(w) ? 8 : 0) + Math.min(6, count(text, w));
      if (!s) return [];
      score += s;
    }
    const at = text.indexOf(words[0]!), len = words[0]!.length;
    const cut = at < 0 ? null : [e.text.slice(Math.max(0, at - 50), at), e.text.slice(at, at + len), e.text.slice(at + len, at + 90)];
    return [{ entry: e, score, cut }];
  }).sort((a, b) => b.score - a.score).slice(0, 12);
}

export function Search({ lang, x, open, close }: { lang: Lang; x: Texts; open: boolean; close: () => void }) {
  const dialog = useRef<HTMLDialogElement>(null), input = useRef<HTMLInputElement>(null);
  const [entries, setEntries] = useState<Entry[] | null>(null), [failed, setFailed] = useState(false), [query, setQuery] = useState("");
  useEffect(() => {
    if (!open) { dialog.current?.close(); return; }
    dialog.current?.showModal();
    input.current?.select();
    if (entries) return;
    // the list is loaded only when somebody searches
    fetch(`${process.env.NEXT_PUBLIC_BASE_PATH ?? ""}/${lang}/search.json`).then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
      .then((list: Entry[]) => { setEntries(list); setFailed(false); }, () => setFailed(true));
  }, [open, entries, lang]);
  const hits = useMemo(() => rank(entries ?? [], query), [entries, query]);
  return (
    <dialog ref={dialog} aria-label={x.searchLabel} onClose={close} onClick={(e) => { if (e.target === dialog.current) close(); }}>
      <input ref={input} type="search" value={query} onChange={(e) => setQuery(e.target.value)} placeholder={x.searchHint} aria-label={x.searchLabel} />
      <ul>
        {hits.map(({ entry, cut }) => (
          <li key={entry.href}><SiteLink href={entry.href} onClick={close}>{entry.title}<small>{entry.group}{cut && <>: …{cut[0]}<mark>{cut[1]}</mark>{cut[2]}…</>}</small></SiteLink></li>
        ))}
        {query.trim() && !hits.length && <li role="status">{failed ? x.searchFail : entries ? x.searchNone : x.loading}</li>}
      </ul>
    </dialog>
  );
}
