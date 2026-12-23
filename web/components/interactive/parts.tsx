"use client";
/** Building blocks of the interactive pictures. */
import { createContext, useContext, useState, type ReactNode } from "react";

export type T = (text: string) => string;
export const Words = createContext<T>((t) => t);
export const useT = () => useContext(Words);
export const Title = createContext("");
export type Colour = "knowledge" | "people" | "program" | "ai" | "good" | "stop";
export const fmt = (n: number) => (n >= 1000 ? `${(n / 1000).toFixed(n < 10000 ? 1 : 0)} s` : `${Math.round(n)} ms`);

/** The frame of a picture. Anything inside with data-tip shows that text under the mouse. */
export function Frame({ sub, children }: { sub?: string; children: ReactNode }) {
  const t = useT(), title = useContext(Title), [tip, setTip] = useState<{ text: string; x: number; y: number } | null>(null);
  return (
    <div className="frame" onPointerLeave={() => setTip(null)} onPointerOver={(e) => {
      const text = (e.target as Element).closest("[data-tip]")?.getAttribute("data-tip"), box = e.currentTarget.getBoundingClientRect();
      setTip(text ? { text, x: Math.min(e.clientX - box.left + 12, box.width - 150), y: e.clientY - box.top - 44 } : null);
    }}>
      <figcaption>{t(title)}</figcaption>
      {sub && <p className="small">{t(sub)}</p>}
      {children}
      {tip && <div className="tip" style={{ left: tip.x, top: tip.y }}>{tip.text}</div>}
    </div>
  );
}
export function Button({ text, onClick, main, pressed, disabled, label }: { text: string; onClick: () => void; main?: boolean; pressed?: boolean; disabled?: boolean; label?: string }) {
  const t = useT();
  return <button type="button" className={main ? "main" : undefined} aria-pressed={pressed} aria-label={label && t(label)} disabled={disabled} onClick={onClick}>{t(text)}</button>;
}
export const Tabs = ({ children }: { children: ReactNode }) => <div className="tabs">{children}</div>;
export const Controls = ({ children }: { children: ReactNode }) => <div className="ctl">{children}</div>;
export function Slider({ name, min, max, value, set, step = 1, unit = "" }: { name: string; min: number; max: number; value: number; set: (n: number) => void; step?: number; unit?: string }) {
  const t = useT();
  return <label>{t(name)}<b>{t(` ${value}${unit}`)}</b><input type="range" min={min} max={max} step={step} value={value} onChange={(e) => set(Number(e.target.value))} /></label>;
}
export function Check({ name, on, set }: { name: string; on: boolean; set: (on: boolean) => void }) {
  return <label className="in"><input type="checkbox" checked={on} onChange={(e) => set(e.target.checked)} />{useT()(name)}</label>;
}
export function Message({ text, good, big = true }: { text: string; good?: boolean; big?: boolean }) {
  return <div aria-live="polite" className={`${big ? "big" : ""} ${good === undefined ? "" : good ? "good" : "badt"}`}>{useT()(text)}</div>;
}
export function Row({ left, right, look = "", code }: { left: ReactNode; right?: ReactNode; look?: "" | "hit" | "bad" | "off"; code?: boolean }) {
  return <div className={`rowline ${look}`}>{code ? <code>{left}</code> : <span>{left}</span>}{right !== undefined && <span>{right}</span>}</div>;
}
export function Bar({ name, value, children }: { name: string; value: string; children: ReactNode }) {
  return <div className="hbar"><span>{useT()(name)}</span><div>{children}</div><b>{useT()(value)}</b></div>;
}
export function Legend({ items }: { items: [Colour, string][] }) {
  const t = useT();
  return <div className="legend">{items.map(([k, text]) => <span key={k} className={`k-${k}`}>{t(text)}</span>)}</div>;
}
