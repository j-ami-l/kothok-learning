"use client";
import { useEffect, useId, useRef, useState } from "react";
import type { Texts } from "@/lib/i18n";

let queue: Promise<unknown> = Promise.resolve(); // Mermaid can draw only one picture at a time

const isDark = () => (document.documentElement.dataset.theme ?? (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")) === "dark";

async function draw(id: string, source: string) {
  const { default: mermaid } = await import("mermaid"); // big library: loaded only when a page has such a diagram
  const css = getComputedStyle(document.documentElement), c = (name: string) => css.getPropertyValue(name).trim();
  await document.fonts.ready;
  mermaid.initialize({
    startOnLoad: false, securityLevel: "strict", theme: "base", fontFamily: getComputedStyle(document.body).fontFamily,
    themeVariables: {
      darkMode: isDark(), fontSize: "16px", background: c("--panel"), mainBkg: c("--bg"), primaryColor: c("--bg"), primaryTextColor: c("--ink"), primaryBorderColor: c("--program"),
      secondaryColor: c("--panel"), tertiaryColor: c("--panel"), tertiaryTextColor: c("--ink"), tertiaryBorderColor: c("--line"), lineColor: c("--mut"), textColor: c("--ink"), edgeLabelBackground: c("--panel"),
      clusterBkg: c("--panel"), clusterBorder: c("--line"), noteBkgColor: c("--mark"), noteTextColor: c("--ink"), noteBorderColor: c("--knowledge"),
    },
  });
  return (await mermaid.render(id, source)).svg;
}

/** A diagram that a document describes with words. If it cannot be drawn, the words stay. */
export function Mermaid({ source, x }: { source: string; x: Texts }) {
  const id = `m${useId().replace(/\W/g, "")}`, box = useRef<HTMLElement>(null);
  const [svg, setSvg] = useState(""), [state, setState] = useState<"wait" | "done" | "failed">("wait");
  useEffect(() => {
    let alive = true, seen = false;
    const run = () => {
      queue = queue.then(() => (alive ? draw(id, source) : "")).then((s) => { if (alive && s) { setSvg(s); setState("done"); } }, () => { if (alive) setState("failed"); });
    };
    const near = new IntersectionObserver(([e]) => { if (e?.isIntersecting) { seen = true; near.disconnect(); run(); } }, { rootMargin: "600px" });
    const again = () => { if (seen) run(); }, colours = matchMedia("(prefers-color-scheme: dark)"), theme = new MutationObserver(again);
    if (box.current) near.observe(box.current);
    theme.observe(document.documentElement, { attributeFilter: ["data-theme"] });
    colours.addEventListener("change", again);
    return () => { alive = false; near.disconnect(); theme.disconnect(); colours.removeEventListener("change", again); };
  }, [id, source]);
  // Inside a shadow root the styles of the site and of the drawing cannot disturb each other
  const place = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!svg || !place.current) return;
    const root = place.current.shadowRoot ?? place.current.attachShadow({ mode: "open" });
    const width = Math.ceil(Number(/viewBox="[-\d.]+ [-\d.]+ ([\d.]+)/.exec(svg)?.[1] ?? 0));
    root.innerHTML = `<style>svg{display:block;margin:auto;height:auto;width:${width}px;max-width:max(100%,${Math.round(width * 0.75)}px)!important}</style>${svg}`;
  }, [svg]);
  return (
    <figure ref={box} className="viz mermaid-box" data-state={state}>
      {svg ? <div className="scroll" tabIndex={0} role="region" aria-label={x.scroll}><div ref={place} /></div>
        : <>{state === "wait" && <p className="note">{x.drawing}</p>}<div className="code draw"><pre tabIndex={0}><code>{source}</code></pre></div></>}
    </figure>
  );
}
