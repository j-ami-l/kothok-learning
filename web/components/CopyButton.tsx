"use client";
import { useRef, useState } from "react";

export function CopyButton({ copy, copied, selected }: { copy: string; copied: string; selected: string }) {
  const [label, setLabel] = useState(copy), ref = useRef<HTMLButtonElement>(null);
  const run = async () => {
    const code = ref.current?.parentElement?.querySelector("code");
    if (!code) return;
    try { await navigator.clipboard.writeText(code.textContent ?? ""); setLabel(copied); }
    catch { getSelection()?.selectAllChildren(code); setLabel(selected); }
    setTimeout(() => setLabel(copy), 1500);
  };
  return <button ref={ref} type="button" className="copy" onClick={run} aria-live="polite">{label}</button>;
}
