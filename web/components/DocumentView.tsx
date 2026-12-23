"use client";
import { useEffect, useRef, useState, type ReactNode } from "react";

/** A document can be read, or seen as its raw text with line numbers. A link to a line (#L12) opens the raw text. */
export function DocumentView({ read, raw, source, children }: { read: string; raw: string; source: ReactNode; children: ReactNode }) {
  const [plain, setPlain] = useState(false), line = useRef("");
  useEffect(() => {
    const look = () => { if (/^#L\d+$/.test(location.hash)) { line.current = location.hash.slice(1); setPlain(true); } };
    queueMicrotask(look);
    addEventListener("hashchange", look);
    return () => removeEventListener("hashchange", look);
  }, []);
  useEffect(() => {
    if (!plain || !line.current) return;
    const row = document.getElementById(line.current);
    line.current = "";
    row?.classList.add("goal"); // :target does not work on a line that was hidden
    row?.scrollIntoView({ behavior: "instant", block: "start" });
  }, [plain]);
  return (
    <div className="wide">
      <div className="tabs"><button type="button" aria-pressed={!plain} onClick={() => setPlain(false)}>{read}</button><button type="button" aria-pressed={plain} onClick={() => setPlain(true)}>{raw}</button></div>
      <div hidden={plain}>{children}</div>
      <div hidden={!plain}>{source}</div>
    </div>
  );
}
