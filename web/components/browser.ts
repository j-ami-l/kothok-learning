"use client";
/** Small helpers for things that only the browser knows. */
import { useCallback, useSyncExternalStore } from "react";

export const store = {
  get<T>(key: string, fallback: T, area: "localStorage" | "sessionStorage" = "localStorage"): T {
    try { return (JSON.parse(window[area].getItem(key) ?? "null") as T) ?? fallback; } catch { return fallback; }
  },
  set(key: string, value: unknown, area: "localStorage" | "sessionStorage" = "localStorage") {
    try { window[area].setItem(key, JSON.stringify(value)); } catch { /* private window */ }
  },
  drop(key: string, area: "localStorage" | "sessionStorage" = "localStorage") {
    try { window[area].removeItem(key); } catch { /* private window */ }
  },
};

const NONE: string[] = [];
let done: string[] | null = null;
const listeners = new Set<() => void>();
const subscribe = (fn: () => void) => {
  const other = (e: StorageEvent) => { if (e.key === "done") { done = null; fn(); } }; // changed in another tab
  listeners.add(fn);
  addEventListener("storage", other);
  return () => { listeners.delete(fn); removeEventListener("storage", other); };
};
/** The finished lessons. They stay in this browser: there is no account and no server. */
export function useDone() {
  const list = useSyncExternalStore(subscribe, () => (done ??= store.get<string[]>("done", NONE)), () => NONE);
  const toggle = useCallback((key: string) => {
    const now = done ?? NONE;
    done = now.includes(key) ? now.filter((k) => k !== key) : [...now, key];
    store.set("done", done);
    listeners.forEach((fn) => fn());
  }, []);
  return { list, toggle };
}

const watch = (query: string) => (fn: () => void) => { const m = matchMedia(query); m.addEventListener("change", fn); return () => m.removeEventListener("change", fn); };
const CALM = "(prefers-reduced-motion: reduce)";
const watchCalm = watch(CALM);
/** True when this person asked their device for less movement. */
export const useCalm = () => useSyncExternalStore(watchCalm, () => matchMedia(CALM).matches, () => false);
