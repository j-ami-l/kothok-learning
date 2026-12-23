// Menu, search, progress, word help, and the player for animated diagrams
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const UP = document.body.dataset.up, KEY = document.body.dataset.page;
const calm = matchMedia("(prefers-reduced-motion:reduce)").matches;
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private window */ } }
};
// T: on Bangla pages, look up the Bangla for an English text (bn.js)
const rx = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), MISS = new Set(), LOW = {}, RULES = [];
for (const [k, v] of Object.entries(window.BN ?? {})) k.includes("{}") ? RULES.push([new RegExp("^" + k.split("{}").map(rx).join("(.+?)") + "$", "s"), v]) : LOW[k.toLowerCase()] = v;
const T = s => {
  if (!window.BN || typeof s !== "string" || !/[A-Za-z]/.test(s) || /[\u0980-\u09ff]/.test(s)) return s;
  const t = s.trim(), put = v => s.replace(t, () => v);
  if (LOW[t.toLowerCase()]) return put(LOW[t.toLowerCase()]);
  for (const [r, v] of RULES) { const m = r.exec(t); if (m) return put(v.replace(/\{(\d)\}/g, (_, n) => T(m[n]))); }
  MISS.add(t);
  return s;
};
const el = (tag, props = {}, ...kids) => {
  const e = Object.assign(document.createElement(tag), props);
  if (props.textContent) e.textContent = T(props.textContent);
  e.append(...kids.map(T));
  return e;
};

$("#theme").onclick = () => {
  const r = document.documentElement;
  const dark = r.dataset.theme ? r.dataset.theme === "dark" : matchMedia("(prefers-color-scheme:dark)").matches;
  r.dataset.theme = dark ? "light" : "dark";
  try { localStorage.setItem("theme", r.dataset.theme); } catch { /* private window */ }
};
$("#menu").onclick = e => e.target.setAttribute("aria-expanded", $("#route").classList.toggle("open"));

// ---- a full file: remember the page it was opened from, and go back to the same place and walk step
const tab = {
  get(k) { try { return JSON.parse(sessionStorage.getItem(k) ?? localStorage.getItem(k)); } catch { return null; } },
  set(k, v) { for (const s of [sessionStorage, localStorage]) try { s.setItem(k, JSON.stringify(v)); } catch { /* private window */ } },
  drop(k) { for (const s of [sessionStorage, localStorage]) try { s.removeItem(k); } catch { /* private window */ } }
};
const cameFrom = tab.get("from"), goback = $(".goback a");
if (goback) {
  if (cameFrom) {
    goback.href = cameFrom.url;
    goback.lang = cameFrom.lang;
    goback.textContent = (cameFrom.lang === "bn" ? "← ফিরে যান: " : "← Back to: ") + cameFrom.title;
    goback.onclick = () => tab.set("return", cameFrom.url);
  }
} else {
  const remember = e => {
    const a = e.target.closest?.("a[href]");
    if (!a || !new URL(a.href).pathname.includes("/code/")) return;
    tab.set("from", { url: location.pathname, title: ($("main h1") ?? $(".brand")).textContent.trim(), lang: document.documentElement.lang, y: scrollY, steps: $$(".viz.walk").map(f => +f.dataset.at || 0) });
  };
  addEventListener("click", remember, true);
  addEventListener("auxclick", remember, true);
  const pressed = tab.get("return") === location.pathname, back = performance.getEntriesByType("navigation")[0]?.type === "back_forward";
  if (cameFrom?.url === location.pathname && (pressed || back)) {
    window.WALK_AT = cameFrom.steps;
    if (pressed) addEventListener("load", () => document.fonts.ready.then(() => scrollTo({ top: cameFrom.y, behavior: "instant" })));
  }
  tab.drop("return");
}

// ---- progress ----
function progress() {
  const done = store.get("done", []);
  $$("li[data-key]").forEach(li => li.classList.toggle("done", done.includes(li.dataset.key)));
  $$("#route details").forEach(d => {
    const n = $(".n", d), k = $$("li.done", d).length;
    n.textContent = d === $("#route").lastElementChild ? "" : T(`${k} of ${n.dataset.count}`);
  });
  const b = $(".done[data-key]");
  if (b?.tagName === "BUTTON") {
    const is = done.includes(b.dataset.key);
    b.classList.toggle("is", is);
    b.textContent = T(is ? "✓ Finished (click to undo)" : "Mark this lesson as finished");
  }
  // "Continue" follows the beginner's road
  const key = (window.ROAD ?? []).find(k => !done.includes(k)), next = key && $(`#route li[data-key="${key}"] a`);
  if (KEY === "g00") $$("article td a").forEach(a => a.classList.toggle("ok", done.includes(a.pathname.split("/").pop().split("-")[0])));
  if ($("#continue") && done.length && next) { $("#continue").href = next.href; $("#continue").textContent = T("Continue: ").trim() + " " + next.textContent; }
}
$("button.done")?.addEventListener("click", e => {
  const k = e.target.dataset.key, d = store.get("done", []);
  store.set("done", d.includes(k) ? d.filter(x => x !== k) : [...d, k]);
  progress();
});
progress();
$("#route .here")?.scrollIntoView({ block: "center" });

// ---- search ----
const dlg = $("#search"), box = $("input", dlg);
const openSearch = () => { dlg.showModal(); box.select(); };
$("#find").onclick = openSearch;
addEventListener("keydown", e => {
  if (e.key === "/" && !/INPUT|TEXTAREA|SELECT/.test(e.target.tagName) && !dlg.open) { e.preventDefault(); openSearch(); }
});
dlg.onclick = e => { if (e.target === dlg) dlg.close(); };
box.oninput = () => {
  const words = box.value.normalize("NFC").toLowerCase().split(/\s+/).filter(Boolean), ul = $("ul", dlg);
  ul.replaceChildren();
  if (!words.length) return;
  const hits = INDEX.map(p => {
    const t = p.t.toLowerCase(), h = p.h.join(" ").toLowerCase(), x = p.x.toLowerCase();
    let s = 0;
    for (const w of words) { const v = (t.includes(w) ? 30 : 0) + (h.includes(w) ? 8 : 0) + Math.min(6, x.split(w).length - 1); if (!v) return null; s += v; }
    return { p, s, at: x.indexOf(words[0]) };
  }).filter(Boolean).sort((a, b) => b.s - a.s).slice(0, 12);
  for (const { p, at } of hits) {
    const small = el("small"), cut = p.x.slice(Math.max(0, at - 50), at + 90), i = cut.toLowerCase().indexOf(words[0]);
    small.append(p.g + (at < 0 ? "" : ": …"));
    if (i >= 0) small.append(cut.slice(0, i), el("mark", { textContent: cut.slice(i, i + words[0].length) }), cut.slice(i + words[0].length) + "…");
    ul.append(el("li", {}, el("a", { href: UP + encodeURI(p.u) }, p.t, small)));
  }
  if (!hits.length) ul.append(el("li", { textContent: "Nothing found. Try one shorter word, for example “cache”." }));
};

// ---- copy buttons ----
$$(".code:not(.draw):not(.src)").forEach(c => {
  const b = el("button", { className: "copy", textContent: "Copy" });
  b.onclick = async () => {
    try { await navigator.clipboard.writeText($("code", c).textContent); b.textContent = T("Copied"); }
    catch { getSelection().selectAllChildren($("code", c)); b.textContent = T("Selected"); }
    setTimeout(() => b.textContent = T("Copy"), 1500);
  };
  c.append(b);
});

// ---- word help: the first time a glossary word appears ----
if (document.body.classList.contains("lesson")) {
  const seen = new Set(), list = WORDS.filter(w => w.w.length > 2 && !w.u.includes("/" + KEY + "-")).sort((a, b) => b.w.length - a.w.length);
  const nodes = $$("article > p:not(.where), article > ul > li, article > ol > li, article .table td");
  for (const n of nodes) {
    for (const t of [...n.childNodes].filter(c => c.nodeType === 3)) {
      for (const w of list) {
        if (seen.has(w.w)) continue;
        const m = new RegExp(`(?<!\\w|\\w-)${w.w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(?!\\w|-\\w)`, /^[A-Z]{2}/.test(w.w) ? "" : "i").exec(t.data);
        if (!m) continue;
        seen.add(w.w);
        const rest = t.splitText(m.index); rest.splitText(m[0].length);
        const b = el("button", { className: "term", textContent: m[0], type: "button" });
        b.onclick = () => help(b, w);
        rest.replaceWith(b);
        break;
      }
    }
  }
}
function help(b, w) {
  $(".pop")?.remove();
  const p = el("div", { className: "pop", role: "status" }, el("b", { textContent: w.w }), document.createElement("br"), w.m + " ");
  if (w.u) p.append(el("a", { href: UP + w.u, textContent: "Open its lesson" }));
  document.body.append(p);
  const r = b.getBoundingClientRect();
  p.style.left = Math.max(8, Math.min(r.left, innerWidth - p.offsetWidth - 8)) + "px";
  p.style.top = r.bottom + scrollY + 6 + "px";
}
addEventListener("click", e => { if (!e.target.closest(".pop,.term")) $(".pop")?.remove(); });
addEventListener("keydown", e => { if (e.key === "Escape") $(".pop")?.remove(); });

// ---- player ----
$$(".viz.flow").forEach(fig => {
  const stories = JSON.parse($("script", fig).textContent), svg = $("svg", fig), dot = $(".packet", svg);
  let st = 0, at = -1, playing = false, run = 0;
  const cap = el("p", { ariaLive: "polite" });
  const play = el("button", { className: "main", textContent: "Play" }), back = el("button", { textContent: "Back" }), next = el("button", { textContent: "Next" }), count = el("span", { className: "count" });
  const say = el("div", { className: "say" }, cap, el("div", { className: "ctl" }, play, back, next, count));
  $(".legend", fig).before(say);
  let tabs;
  if (stories.length > 1) {
    tabs = el("div", { className: "tabs" }, ...stories.map((s, i) => { const b = el("button", { textContent: s.name }); b.onclick = () => { stop(); st = i; at = -1; show(); go(0); }; return b; }));
    $(".scroll", fig).before(tabs);
  }
  const steps = () => stories[st].steps;
  function show() {
    const s = steps()[at];
    svg.classList.toggle("on", !!s);
    $$(".hot", svg).forEach(x => x.classList.remove("hot"));
    s?.n.forEach(n => $(`[data-n="${n}"]`, svg).classList.add("hot"));
    s?.e.forEach(([i]) => { const p = $(`[data-e="${i}"]`, svg); p.classList.add("hot"); if (p.nextElementSibling?.matches(".elabel")) p.nextElementSibling.classList.add("hot"); });
    cap.textContent = s ? s.t : T("Press Play to watch it, or Next to go step by step.");
    count.textContent = T(s ? `Step ${at + 1} of ${steps().length}` : `${steps().length} step${steps().length > 1 ? "s" : ""}`);
    back.disabled = at < 0; next.disabled = at >= steps().length - 1;
    play.textContent = T(playing ? "Pause" : at >= steps().length - 1 ? "Play again" : "Play");
    if (tabs) [...tabs.children].forEach((b, i) => b.setAttribute("aria-pressed", i === st));
  }
  async function go(i) {
    const mine = ++run;
    at = i; dot.style.visibility = "hidden"; show();
    const s = steps()[at];
    if (!s) return;
    focus(s);
    if (!calm) for (const [e, dir] of s.e) {
      const p = $(`[data-e="${e}"]`, svg), len = p.getTotalLength(), ms = Math.min(1100, 350 + len * 1.6), t0 = performance.now();
      dot.style.visibility = "visible";
      await new Promise(done => {
        (function f(now) {
          if (mine !== run) return done();
          const k = Math.min(1, Math.max(0, (now - t0) / ms)), q = k * k * (3 - 2 * k), pt = p.getPointAtLength(len * (dir > 0 ? q : 1 - q));
          dot.setAttribute("cx", pt.x); dot.setAttribute("cy", pt.y);
          k < 1 ? requestAnimationFrame(f) : done();
        })(t0);
      });
      if (mine !== run) return;
    }
    dot.style.visibility = "hidden";
    if (!playing) return;
    await new Promise(r => setTimeout(r, 900 + s.t.length * 38));
    if (mine !== run || !playing) return;
    if (at < steps().length - 1) go(at + 1); else { playing = false; show(); }
  }
  // on a small screen, bring the active boxes into view
  function focus(s) {
    const sc = $(".scroll", fig);
    if (sc.scrollWidth <= sc.clientWidth + 4) return;
    const r = $(`[data-n="${s.n.at(-1)}"]`, svg).getBoundingClientRect(), v = sc.getBoundingClientRect();
    sc.scrollBy({ left: r.left - v.left - (v.width - r.width) / 2, behavior: calm ? "auto" : "smooth" });
  }
  function stop() { playing = false; run++; dot.style.visibility = "hidden"; }
  play.onclick = () => { if (playing) { stop(); show(); } else { playing = true; go(at >= steps().length - 1 ? 0 : at + 1); } };
  next.onclick = () => { stop(); go(at + 1); };
  back.onclick = () => { stop(); at > 0 ? go(at - 1) : (at = -1, show()); };
  show();
});
