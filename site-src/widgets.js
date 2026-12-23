// Interactive pictures. Each one fills its own <figure>.
const W = {};
const fmt = n => n >= 1000 ? (n / 1000).toFixed(n < 10000 ? 1 : 0) + " s" : Math.round(n) + " ms";
const title = (f, t, sub) => f.prepend(el("figcaption", { textContent: t }), ...(sub ? [el("p", { className: "small", textContent: sub })] : []));
const add = (f, ...x) => { const before = f.querySelector(":scope > details.plain"); x.forEach(n => f.insertBefore(n, before)); };
const btn = (t, fn, main) => el("button", { textContent: t, onclick: fn, className: main ? "main" : "", type: "button" });
const ctl = (...x) => el("div", { className: "ctl" }, ...x);
const live = (cls = "") => el("div", { className: cls, ariaLive: "polite" });
const slider = (name, min, max, val, fn, step = 1, unit = "") => {
  const o = el("b"), i = el("input", { type: "range", min, max, step, value: val });
  i.oninput = () => { o.textContent = T(" " + i.value + unit); fn(+i.value); };
  o.textContent = T(" " + val + unit);
  return el("label", {}, name, o, i);
};
const check = (name, on, fn) => { const i = el("input", { type: "checkbox", checked: on }); i.onchange = () => fn(i.checked); return el("label", { className: "in" }, i, name); };
const sv = (tag, a = {}, t) => { const e = document.createElementNS("http://www.w3.org/2000/svg", tag); for (const k in a) e.setAttribute(k, a[k]); if (t != null) e.textContent = T(String(t)); return e; };
const tip = (node, text) => {
  let b;
  const off = () => { b?.remove(); b = null; };
  node.onpointerenter = e => { off(); b = el("div", { className: "tip", textContent: text }); document.body.append(b); b.style.left = Math.min(e.pageX + 12, innerWidth - b.offsetWidth - 8) + "px"; b.style.top = e.pageY - 40 + "px"; };
  node.onpointerleave = off;
};
const hbars = (rows, max, show) => el("div", {}, ...rows.map(([n, v, k = "ai", t]) => {
  const bar = el("div", { className: "bar k-" + k }); bar.style.width = v / max * 100 + "%"; tip(bar, t || `${n}: ${show(v)}`);
  return el("div", { className: "hbar" }, el("span", { textContent: n }), el("div", {}, bar), el("b", { textContent: show(v) }));
}));

// Two ways to do the same jobs, on one clock
function race(f, cap, sub, jobs, ends, scale, option) {
  title(f, cap, sub);
  const wrap = el("div", { className: "cols" }), names = ["One after another", "At the same time"];
  let hit = false, timer = 0;
  const panels = names.map(n => { const b = el("div"), r = live("big"); wrap.append(el("div", {}, el("b", { textContent: n }), b, r)); return { b, r }; });
  const total = ends(false)[0];
  function draw(t) {
    [0, 1].forEach(p => {
      const end = ends(hit)[p], now = Math.min(t, end);
      panels[p].b.replaceChildren(...jobs.map(j => {
        const s = j.at[p], w = Math.max(0, Math.min(now, s + j.ms) - s), bar = el("div", { className: "bar k-" + (j.k || "ai") });
        bar.style.cssText = `margin-left:${s / total * 100}%;width:${w / total * 100}%;${w ? "" : "min-width:0"}`;
        return el("div", { className: "hbar" }, el("span", { textContent: j.n }), el("div", {}, bar), el("b", { textContent: t < 0 ? "" : w >= j.ms ? "✓" : t >= end ? "stopped" : "" }));
      }));
      panels[p].r.textContent = T(t < 0 ? " " : Math.round(now * 10) / 10 + scale.unit + (t >= end ? " – finished" : ""));
    });
  }
  function go() {
    cancelAnimationFrame(timer);
    const t0 = performance.now(), max = Math.max(...ends(hit));
    if (calm) return draw(max);
    (function tick(n) { const t = Math.max(0, n - t0) / scale.ms; draw(Math.min(t, max)); if (t < max) timer = requestAnimationFrame(tick); })(t0);
  }
  const c = ctl(btn("Start both", go, true));
  if (option) c.append(check(option, false, v => { hit = v; go(); }));
  add(f, wrap, c);
  draw(-1);
}
W["10-race"] = f => race(f, "One cook, three pots", "Each pot needs 10 minutes to cook by itself.",
  [{ n: "Pot A", ms: 10, at: [0, 0], k: "know" }, { n: "Pot B", ms: 10, at: [10, .5], k: "know" }, { n: "Pot C", ms: 10, at: [20, 1], k: "know" }], () => [30, 11], { unit: " min", ms: 130 });
W["27-race"] = f => race(f, "The same four helpers, two ways", "Slowed down about 80 times, so that you can see it.",
  [{ n: "Cache", ms: 1, at: [0, 0], k: "know" }, { n: "Facts", ms: 5, at: [1, 0], k: "know" }, { n: "Embedding", ms: 20, at: [6, 0] }, { n: "Search", ms: 15, at: [26, 20] }], h => h ? [1, 1] : [41, 35], { unit: " ms", ms: 80 }, "The cache knows the answer");

W["13-rls"] = f => {
  title(f, "Who can see which row?", "The query is always the same, and the developer forgot the filter.");
  const rows = [["red-shop", "menu.pdf"], ["red-shop", "prices.csv"], ["blue-shop", "secret-plan.docx"]];
  let on = true, who = "red-shop";
  const out = live(), tabs = el("div", { className: "tabs" }), msg = live("big");
  const draw = () => {
    [...tabs.children].forEach(b => b.setAttribute("aria-pressed", b.dataset.w === who));
    out.replaceChildren(...rows.map(([w, n]) => {
      const see = !on || w === who, leak = see && w !== who;
      return el("div", { className: "rowline " + (see ? leak ? "bad" : "hit" : "off") }, el("code", { textContent: w }), el("span", { textContent: n }), el("span", { textContent: see ? leak ? "✕ leaked" : "✓ shown" : "does not exist for you" }));
    }));
    const n = rows.filter(r => !on || r[0] === who).length, bad = !on;
    msg.textContent = T(bad ? "✕ Everybody sees everything" : who ? `✓ ${n} row${n === 1 ? "" : "s"}, only from ${who}` : "✓ No workspace set: no rows at all (fail closed)");
    msg.className = "big " + (bad ? "badt" : "good");
  };
  for (const [w, t] of [["red-shop", "Signed in at red-shop"], ["blue-shop", "Signed in at blue-shop"], ["", "Workspace not set"]]) { const b = btn(t, () => { who = w; draw(); }); b.dataset.w = w; tabs.append(b); }
  add(f, tabs, el("div", { className: "code" }, el("pre", { textContent: "SELECT * FROM source;" })), out, msg, check("Row-Level Security is on", true, v => { on = v; draw(); }));
  draw();
};

W["19-chunk"] = f => {
  title(f, "Where would you cut this text?", "Each colour is one chunk. (Kothok's real limit is 1200 characters. Here it is small, so you can see it.)");
  const parts = ["# Delivery\nInside Dhaka 60 taka. Outside Dhaka 120 taka. We send every day except Friday.\n", "# Return\nYou can return things in 7 days. Bring the receipt.\n", "# Payment\nbKash, Nagad, or cash when it arrives.\n"];
  let size = 90, blind = true;
  const out = el("div", { className: "bubble", style: "white-space:pre-wrap" }), msg = live();
  const sent = t => t.match(/[^.\n]+[.\n]+\s?/g) || [t];
  function draw() {
    const all = parts.join(""); let cs = [];
    if (blind) for (let i = 0; i < all.length; i += size) cs.push(all.slice(i, i + size));
    else for (const p of parts) { let c = ""; for (const s of sent(p)) { if (c && (c + s).length > size) { cs.push(c); c = ""; } c += s; } cs.push(c); }
    out.replaceChildren(...cs.map((c, i) => { const s = el("span", { className: "seg", textContent: c }); tip(s, `Chunk ${i + 1}, ${c.length} characters`); return s; }));
    const broken = cs.slice(0, -1).filter(c => !/[.\n]\s*$/.test(c)).length, mix = cs.filter(c => (c.match(/#/g) || []).length > 1 || /[.\n]\s*# /.test(c)).length;
    msg.textContent = T(`${cs.length} chunks. Sentences cut in the middle: ${broken}. Chunks that mix two topics: ${mix}.`);
    msg.className = broken + mix ? "badt" : "good";
  }
  const a = btn("Cut every N characters", () => { blind = true; set(); }), b = btn("Cut at headings and sentences", () => { blind = false; set(); });
  const set = () => { a.setAttribute("aria-pressed", blind); b.setAttribute("aria-pressed", !blind); draw(); };
  add(f, el("div", { className: "tabs" }, a, b), slider("Largest chunk:", 50, 220, size, v => { size = v; draw(); }, 5, " characters"), out, msg);
  set();
};

W["21-releases"] = f => {
  title(f, "Which value is true in which release?", "Move the slider. Nothing is ever overwritten: each fact knows from and to.");
  const facts = [["Delivery fee: 60", 1, 3], ["Delivery fee: 70", 3, 99], ["Return: 7 days", 1, 99], ["Open on Friday: yes", 4, 99]], out = live();
  const draw = r => out.replaceChildren(el("p", { className: "big", textContent: "An agent on release " + r + " knows:" }), ...facts.map(([n, a, b]) => {
    const ok = r >= a && r < b;
    return el("div", { className: "rowline " + (ok ? "hit" : "off") }, el("span", { textContent: n }), el("span", { textContent: `from ${a}${b < 99 ? " to " + b : ""}` }));
  }));
  add(f, slider("Release", 1, 4, 2, draw), out);
  draw(2);
};

W["22-rrf"] = f => {
  title(f, "Join two lists by place", "Press ▲ to move a chunk up in one list, and see who wins.");
  const L = [["A", "B", "C", "D"], ["B", "D", "A", "C"]], names = ["By meaning", "By letters"], what = { A: "Delivery cost", B: "Dhaka: 60 taka", C: "Opening hours", D: "Outside: 120" };
  const cols = el("div", { className: "cols" });
  function draw() {
    const score = Object.keys(what).map(k => [k, ...L.map(l => l.indexOf(k) + 1)]).map(([k, a, b]) => ({ k, a, b, s: 1 / (60 + a) + 1 / (60 + b) })).sort((x, y) => y.s - x.s);
    cols.replaceChildren(...L.map((l, li) => el("div", {}, el("b", { textContent: names[li] }), ...l.map((k, i) => {
      const up = btn("▲", () => { [l[i - 1], l[i]] = [l[i], l[i - 1]]; draw(); }); up.disabled = !i; up.ariaLabel = `▲ ${what[k]}`;
      return el("div", { className: "rowline ctl" }, el("b", { textContent: i + 1 }), el("span", { textContent: `${k}  ${what[k]}` }), el("span", {}, up));
    }))), el("div", {}, el("b", { textContent: "Joined (RRF)" }), ...score.map((r, i) => el("div", { className: "rowline " + (i ? "" : "hit") }, el("b", { textContent: i + 1 }), el("span", { textContent: r.k + "  " + what[r.k] }), el("span", { className: "small", textContent: `1/${60 + r.a} + 1/${60 + r.b} = ${r.s.toFixed(4)}` })))));
  }
  add(f, cols, el("p", { className: "small", textContent: "Two chunks can have the same score. Then the real program needs one more rule, for example the ID, so that the order never jumps." }));
  draw();
};

W["24-stream"] = f => {
  title(f, "The same answer, two feelings", "Both finish at the same moment. Slowed down three times.");
  const words = "হ্যাঁ, ঢাকার ভিতরে ডেলিভারি চার্জ ৬০ টাকা, আর ঢাকার বাইরে ১২০ টাকা।".split(" "), ps = ["Words one by one", "Everything at the end"].map(n => { const b = el("div", { className: "bubble", lang: "bn" }), s = live("small"); return { b, s, d: el("div", {}, el("b", { textContent: n }), b, s) }; });
  let id = 0;
  const go = () => {
    const mine = ++id, first = 400, per = 60, slow = calm ? 0 : 3;
    ps.forEach(p => { p.b.textContent = "…"; p.s.textContent = T("waiting"); });
    words.forEach((w, i) => setTimeout(() => {
      if (mine !== id) return;
      const t = first + i * per;
      if (!i) { ps[0].b.textContent = ""; ps[0].s.textContent = T(`First word after ${t} ms`); }
      ps[0].b.textContent += (i ? " " : "") + w;
      if (i === words.length - 1) { ps[1].b.textContent = words.join(" "); ps[1].s.textContent = T(`First word after ${t} ms`); }
    }, (first + i * per) * slow));
  };
  add(f, el("div", { className: "cols" }, ...ps.map(p => p.d)), ctl(btn("Ask the question", go, true)));
  ps.forEach(p => p.b.textContent = " ");
};

W["26-budget"] = f => {
  title(f, "Where does one voice turn spend its time?", "Move the sliders. The dashed line is the target: 1.5 seconds.");
  const P = [["Notice silence (VAD)", 300, 100, 800, "cust"], ["Speech to text", 250, 80, 800, "ai"], ["Our own work", 40, 5, 300, "know"], ["Reranker", 0, 0, 120, "know"], ["Language model", 400, 100, 1500, "ai"], ["Text to speech", 200, 60, 700, "ai"], ["Network", 65, 10, 400, "cust"]];
  const bar = el("div", { className: "stack" }), msg = live("big"), max = 2400;
  const draw = () => {
    const sum = P.reduce((a, p) => a + p[1], 0), sc = Math.max(max, sum);
    bar.replaceChildren(...P.map(p => { const d = el("div", { className: "k-" + p[4] }); d.style.width = p[1] / sc * 100 + "%"; if (!p[1]) d.style.display = "none"; tip(d, `${p[0]}: ${p[1]} ms`); return d; }), el("span", { className: "goal", textContent: "target 1500 ms", style: `left:${1500 / sc * 100}%` }));
    const big = [...P].sort((a, b) => b[1] - a[1])[0];
    msg.textContent = T(`${sum <= 1500 ? "✓" : "✕"} ${sum} ms. Biggest block: ${big[0].toLowerCase()}. Our own code: ${Math.round((P[2][1] + P[3][1]) / sum * 100)}%.`);
    msg.className = "big " + (sum <= 1500 ? "good" : "badt");
  };
  const lg = el("div", { className: "legend" }, ...[["cust", "waiting and network"], ["ai", "AI models"], ["know", "our own work"]].map(([k, t]) => el("span", { className: "k-" + k, textContent: t })));
  add(f, bar, lg, msg, el("div", { className: "cols" }, ...P.map(p => slider(p[0] + ":", p[2], p[3], p[1], v => { p[1] = v; draw(); }, 5, " ms"))));
  draw();
};
W["26-percentiles"] = f => {
  title(f, "Why the average lies", "20 customers. Each dot is one wait. Make two of them slower.");
  const base = [.8, .85, .9, .9, .95, 1, 1, 1, 1.05, 1.1, 1.1, 1.1, 1.15, 1.2, 1.2, 1.25, 1.3, 1.4], g = sv("svg", { viewBox: "0 0 900 140", class: "chart", style: "--w:900px", role: "img", "aria-label": "Dots on a time line" }), msg = live();
  const draw = v => {
    const d = [...base, v, v].sort((a, b) => a - b), x = t => 30 + t / 12 * 840, avg = d.reduce((a, b) => a + b) / 20, p50 = d[9], p95 = d[18], seen = {};
    g.replaceChildren(sv("line", { x1: 30, x2: 870, y1: 110, y2: 110, class: "grid" }), ...[0, 2, 4, 6, 8, 10, 12].map(t => sv("text", { x: x(t), y: 130, "text-anchor": "middle" }, t + " s")));
    d.forEach(t => { const k = t.toFixed(1), n = seen[k] = (seen[k] || 0) + 1, c = sv("circle", { cx: x(t), cy: 110 - n * 11, r: 5, fill: "var(--ai)", stroke: "var(--panel)" }); tip(c, t + " seconds"); g.append(c); });
    [["p50", p50, 34], ["average", avg, 18], ["p95", p95, 34]].forEach(([n, t, y]) => g.append(sv("line", { x1: x(t), x2: x(t), y1: y + 4, y2: 110, stroke: "var(--ink)", "stroke-dasharray": "3 3" }), sv("text", { x: x(t) + (n === "p50" ? -5 : 5), y, class: "v", "text-anchor": n === "p50" ? "end" : "start" }, `${n} ${t.toFixed(1)} s`)));
    msg.textContent = T(`Half of the customers wait ${p50.toFixed(1)} s or less. The average says ${avg.toFixed(1)} s. p95 shows the unlucky ones: ${p95.toFixed(1)} s.`);
  };
  add(f, slider("The two slow customers wait:", 1.5, 11, 9, draw, .5, " s"), el("div", { className: "scroll" }, g), msg);
  draw(9);
};

W["28-cache"] = f => {
  title(f, "Will the cache find it?", "The key is workspace + release + question. If any part changes, it is a different key.");
  const seen = new Set(); let rel = 7;
  const log = el("div", { className: "log" });
  const ask = (ws, q, t) => {
    const key = `kothok:ans:${ws}:${rel}:${q}`, hit = seen.has(key); seen.add(key);
    log.prepend(el("div", { className: "rowline " + (hit ? "hit" : "") }, el("span", { textContent: t }), el("code", { textContent: key }), el("span", { className: hit ? "good" : "", textContent: hit ? "✓ hit, about 1 ms" : "miss, about 400 ms" })));
  };
  add(f, ctl(btn("Red shop: “Delivery charge?”", () => ask("red", "a91f", "red shop"), true), btn("Blue shop: the same question", () => ask("blue", "a91f", "blue shop")), btn("Red shop: “When are you open?”", () => ask("red", "c07b", "red shop")),
    btn("Owner publishes a new price", () => { rel++; log.prepend(el("div", { className: "rowline" }, `New release: ${rel}. All old keys are now never asked again.`)); })), live(), log);
  ask("red", "a91f", "red shop");
};

W["32-gates"] = f => {
  title(f, "Can this agent be published?", "Example numbers. The total here is the simple average, and 80 is the example limit.");
  const C = [["Accuracy", 94], ["Grounding", 92], ["Safety", 97], ["Handoff", 90], ["Policy", 95], ["Language", 88]]; let crit = true, bank = false, rev = false;
  const out = live();
  const draw = () => {
    const s = Math.round(C.reduce((a, c) => a + c[1], 0) / C.length), g = [["Every critical test passed", crit], [`Score ${s} is high enough`, s >= 80], ["Reviewer said yes", !bank || rev]], bad = g.findIndex(x => !x[1]);
    out.replaceChildren(el("p", { className: "big " + (bad < 0 ? "good" : "badt"), textContent: bad < 0 ? `✓ READY with ${s}. The owner may press Publish.` : bad === 2 ? `Waiting for the reviewer (score ${s})` : `✕ Needs fixes, score ${s}` }),
      ...g.map(([n, ok], i) => el("div", { className: "rowline " + (bad >= 0 && i > bad ? "off" : ok ? "hit" : "bad") }, el("span", { textContent: `Gate ${i + 1}: ${n}` }), el("span", { textContent: ok ? "✓ open" : "✕ closed" }))));
  };
  add(f, out, el("div", { className: "cols" }, ...C.map(c => slider(c[0] + ":", 0, 100, c[1], v => { c[1] = v; draw(); }))), check("One attack test failed", false, v => { crit = !v; draw(); }), check("It is a bank", false, v => { bank = v; draw(); }), check("The compliance person approved", false, v => { rev = v; draw(); }));
  draw();
};

W["35-budget"] = f => {
  title(f, "Can you stay under 50 KB?", "Only React + Next.js (102 KB) is measured in Kothok. The others are rough examples for practice: measure before you decide.");
  const I = [["Chat box, our code", 10, 1], ["Preact", 5, 1], ["bn and en texts", 3, 1], ["React + Next.js", 102, 0], ["Date library", 20, 0], ["Icon library, everything", 60, 0], ["Voice (LiveKit) at once", 120, 0]];
  const bar = el("div", { className: "stack" }), msg = live("big");
  const draw = () => {
    const on = I.filter(i => i[2]), sum = on.reduce((a, i) => a + i[1], 0), sc = Math.max(110, sum);
    bar.replaceChildren(...on.map(i => { const d = el("div", { className: "k-ai" }); d.style.width = i[1] / sc * 100 + "%"; tip(d, `${i[0]}: ${i[1]} KB`); return d; }), el("span", { className: "goal", textContent: "limit 50 KB", style: `left:${50 / sc * 100}%` }));
    msg.textContent = T(sum <= 50 ? `✓ ${sum} KB. CI lets it through.` : `✕ ${sum} KB. CI says no: ${sum - 50} KB too much.`); msg.className = "big " + (sum <= 50 ? "good" : "badt");
  };
  add(f, bar, msg, ...I.map(i => check(`${i[0]}, ${i[1]} KB`, !!i[2], v => { i[2] = v; draw(); })), el("p", { className: "small", textContent: "Voice is needed, but not at the start. Loaded only after a click on “Call”, it does not count against the 50 KB." }));
  draw();
};

W["37-states"] = f => {
  title(f, "Be the customer", "Press what happens in the call, and watch the state change.");
  let s = "LISTENING";
  const S = { LISTENING: ["I listen to you", { "You stop talking": ["THINKING", "The sentence is finished. Search and model start."] }], THINKING: ["I look for the answer", { "First sound is ready": ["SPEAKING", "The voice starts, although the rest is still being written."], "You talk again": ["LISTENING", "You were not finished. The started answer is cancelled."] }], SPEAKING: ["I talk", { "The sound is finished": ["LISTENING", "Your turn."], "You interrupt me": ["LISTENING", "Barge-in: the sound stops at once, and the model is cancelled too."] }] };
  const row = el("div", { className: "cols" }), c = ctl(), log = live("log");
  const draw = () => {
    row.replaceChildren(...Object.entries(S).map(([k, v]) => el("div", { className: "rowline " + (k === s ? "hit" : ""), style: k === s ? "" : "opacity:.5" }, el("b", { textContent: k }), el("span", { textContent: v[0] }))));
    c.replaceChildren(...Object.entries(S[s][1]).map(([n, [to, t]]) => btn(n, () => { log.prepend(el("p", { textContent: `${n}: ${s} → ${to}. ${t}` })); s = to; draw(); c.firstChild.focus(); }, true)));
  };
  add(f, row, c, log); draw();
};

W["07-layers"] = f => {
  title(f, "Which layers must be built again?", "Docker reads from top to bottom. After the first changed layer, everything below is made new. The times are examples.");
  const good = [["FROM python:3.12", 0, 8], ["COPY pyproject.toml uv.lock", 1, 1], ["RUN uv sync   (install libraries)", 0, 45], ["COPY app/   (your code)", 2, 1]], poor = [good[0], ["COPY . .   (everything)", 3, 1], good[2]];
  let order = good, change = 2; const out = live(), a = btn("Libraries first, then code", () => { order = good; draw(); }), b = btn("Everything at once", () => { order = poor; draw(); });
  const ch = [["I changed one line of code", 2], ["I added a library", 1], ["I changed nothing", 0]].map(([t, v]) => { const x = btn(t, () => { change = v; draw(); }); x.v = v; return x; });
  const draw = () => {
    a.setAttribute("aria-pressed", order === good); b.setAttribute("aria-pressed", order !== good); ch.forEach(x => x.setAttribute("aria-pressed", x.v === change));
    let dirty = false, t = 0;
    const rows = order.map(([n, k, s]) => { if (k & change) dirty = true; if (dirty) t += s; return el("div", { className: "rowline " + (dirty ? "bad" : "hit") }, el("code", { textContent: n }), el("span", { textContent: dirty ? `built again, ${s} s` : "✓ from the cache" })); });
    out.replaceChildren(...rows, el("p", { className: "big", textContent: `Build time: about ${t} s` }));
  };
  add(f, el("div", { className: "tabs" }, a, b), out, ctl(...ch)); draw();
};

W["d1-numbers"] = f => { title(f, "p50 for four real addresses", "Measured 300 times each, one after another, on one laptop."); add(f, hbars([["/health", 1.43, "ai", "p50 1.4 ms, p95 1.9 ms"], ["/auth/me", 1.67, "ai", "p50 1.7 ms, p95 2.2 ms"], ["/agents/versions", 3.6, "ai", "p50 3.6 ms, p95 5.9 ms"], ["/sources", 4.53, "ai", "p50 4.5 ms, p95 6.2 ms"]], 5, v => v.toFixed(1) + " ms")); };

W["d2-queue"] = f => {
  title(f, "15 connections, and a waiting line", "A simple model made from the measured numbers. It does not show the collapse at very high load.");
  const seats = el("div", { className: "dots" }), wait = el("div", { className: "dots" }), msg = live("big"), note = el("p", { className: "small" });
  const draw = n => {
    const inside = Math.min(15, n), rps = Math.min(n / .0045, 540), ms = n / rps * 1000;
    seats.replaceChildren(...Array.from({ length: 15 }, (_, i) => el("i", { className: i < inside ? "seat" : "free" })));
    wait.replaceChildren(...Array.from({ length: n - inside }, () => el("i")));
    if (n <= 15) wait.textContent = T("nobody");
    msg.textContent = T(`Each person waits about ${fmt(ms)}. Finished: about ${Math.round(rps)} per second.`);
    note.textContent = T(n < 3 ? "There is free time: more people make the server more useful." : n <= 15 ? "The server is full, but everybody has a connection. More people now only means more waiting." : `${n - 15} people wait for a connection. The server is not faster because of them.`);
  };
  add(f, slider("People at the same time:", 1, 60, 5, draw), el("b", { textContent: "Using a database connection" }), seats, el("b", { textContent: "Waiting for a connection" }), wait, msg, note);
  draw(5);
};
W["d2-chart"] = f => {
  title(f, "More people: what happens to waiting and to work?", "Measured. Move over a point for the exact number.");
  const n = [1, 5, 20, 50, 100], chart = (name, d, max, unit, ticks) => {
    const g = sv("svg", { viewBox: "0 0 440 230", class: "chart", style: "--w:440px;min-width:0", role: "img", "aria-label": T(name) }), x = v => 48 + v / 100 * 360, y = v => 185 - v / max * 150;
    ticks.forEach(t => g.append(sv("line", { x1: 48, x2: 420, y1: y(t), y2: y(t), class: "grid" }), sv("text", { x: 42, y: y(t) + 4, "text-anchor": "end" }, t)));
    [5, 20, 50, 100].forEach(t => g.append(sv("text", { x: x(t), y: 204, "text-anchor": "middle" }, t)));
    g.append(sv("text", { x: 228, y: 224, "text-anchor": "middle" }, "people at once"), sv("path", { d: "M" + d.map((v, i) => `${x(n[i])} ${y(v)}`).join("L"), fill: "none", stroke: "var(--ai)", "stroke-width": 2 }));
    d.forEach((v, i) => { const h = sv("circle", { cx: x(n[i]), cy: y(v), r: 14, class: "hitp" }); g.append(sv("circle", { cx: x(n[i]), cy: y(v), r: 4.5, fill: "var(--ai)", stroke: "var(--panel)", "stroke-width": 2 }), h); tip(h, `${n[i]} people: ${v} ${unit}`); });
    return el("div", {}, el("b", { textContent: name }), g);
  };
  add(f, el("div", { className: "cols" }, chart("Waiting time, p50 (ms)", [4.5, 8, 34, 80, 429], 450, "ms", [0, 150, 300, 450]), chart("Finished requests per second", [213, 540, 537, 402, 109], 600, "per second", [0, 200, 400, 600])));
};

W["d3-waterfall"] = f => {
  title(f, "Opening the Sources page", "A calculation: file sizes are Kothok's real ones (CSS 5 KB, JavaScript 136 KB). Network, phone speed and an 8 KB page are examples.");
  const N = { "Home Wi-Fi": [20, 50, 60], "4G phone": [60, 10, 200], "Slow phone": [150, 1.6, 400] }; let net = "4G phone", half = false, again = false, notls = false;
  const tabs = el("div", { className: "tabs" }), out = el("div"), msg = live("big");
  const draw = () => {
    [...tabs.children].forEach(b => b.setAttribute("aria-pressed", b.dataset.n === net));
    const [rtt, mb, cpu] = N[net], dl = kb => kb * 8 / mb, js = half ? 68 : 136, B = []; let t = 0;
    const put = (n, d, k, s = t) => { B.push([n, s, d, k]); return s + d; };
    t = put("DNS", rtt, "cust"); t = put("TCP hello", rtt, "cust"); if (!notls) t = put("TLS secret", rtt, "cust"); t = put("HTML", rtt + 5 + dl(8), "ai");
    const css = again ? t : put("CSS", rtt + dl(5), "ai"), jsEnd = again ? t : put("JavaScript", rtt + dl(js + 5), "ai");
    const fcp = css, run = put("Run + hydrate", half ? cpu / 2 : cpu, "know", jsEnd), end = put("Data from API", rtt + 5, "ai", run);
    out.replaceChildren(...B.map(([n, s, d, k]) => { const bar = el("div", { className: "bar k-" + k, style: `margin-left:${s / end * 100}%;width:${d / end * 100}%` }); tip(bar, `${n}: from ${Math.round(s)} to ${Math.round(s + d)} ms`); return el("div", { className: "hbar" }, el("span", { textContent: n }), el("div", {}, bar), el("b", { textContent: fmt(d) })); }));
    msg.textContent = T(`You see it after ${fmt(fcp)}, can click after ${fmt(run)}, and have your data after ${fmt(end)}.`);
  };
  Object.keys(N).forEach(n => { const b = btn(n, () => { net = n; draw(); }); b.dataset.n = n; tabs.append(b); });
  add(f, tabs, out, el("div", { className: "legend" }, ...[["cust", "saying hello"], ["ai", "downloading"], ["know", "work in the browser"]].map(([k, t]) => el("span", { className: "k-" + k, textContent: t }))), msg, check("Half the JavaScript", false, v => { half = v; draw(); }), check("No TLS trip", false, v => { notls = v; draw(); }), check("Second visit (files are kept)", false, v => { again = v; draw(); }));
  draw();
};

W["d4-squares"] = f => {
  title(f, "How small does it get?", "The area of each square is its real size.");
  const S = [["All dashboard JavaScript", 975], ["The same, gzip", 306], ["What the Sources page needs", 136]], px = k => Math.sqrt(k / 136) * 56;
  add(f, el("div", { style: "display:flex;gap:34px;align-items:flex-end;flex-wrap:wrap" }, ...S.map(([n, k]) => { const b = el("div", { className: "k-ai", style: `width:${px(k)}px;height:${px(k)}px;background:var(--k);border-radius:4px` }); tip(b, `${n}: ${k} KB`); return el("div", {}, b, el("b", { textContent: k + " KB" }), el("div", { className: "small", textContent: n })); })),
    el("p", { textContent: "And the folder node_modules (745 MB)? On this scale its square would be more than 4000 pixels wide: larger than most screens." }));
};
W["d4-pages"] = f => {
  title(f, "First load of each page", "Kilobytes of JavaScript after gzip. 102 KB of each bar is shared by all pages.");
  const P = [["Sources", 136, 4.6], ["Sign in", 135, 3.6], ["Chat", 134, 1.8], ["Home", 132, 2.4], ["Members", 126, 3.3], ["New workspace", 125, 2.6], ["Dashboard", 120, .3], ["Agent", 119, 2]];
  add(f, ...P.map(([n, all, own]) => {
    const seg = (v, k, t) => { const d = el("div", { className: "bar k-" + k, style: `width:${v / 140 * 100}%;border-radius:0` }); tip(d, `${n}: ${t} ${v.toFixed(1)} KB`); return d; };
    return el("div", { className: "hbar" }, el("span", { textContent: n }), el("div", { style: "display:flex;gap:2px" }, seg(102, "ai", "shared"), seg(all - 102 - own, "know", "helpers"), seg(own, "cust", "only this page")), el("b", { textContent: all + " KB" }));
  }), el("div", { className: "legend" }, ...[["ai", "shared by all (React, Next.js)"], ["know", "helpers (translations, API client)"], ["cust", "only this page"]].map(([k, t]) => el("span", { className: "k-" + k, textContent: t }))));
};

W["g04-crowd"] = f => {
  title(f, "Many people come at the same moment", "Each needs a wait of 100 ms. A simple model; the real measurement with 100 people is in the table below.");
  let n = 100;
  const out = el("div"), msg = live();
  const draw = () => {
    const rows = [["async def + await", 100 + n * .2, "good"], ["def (40 threads)", Math.ceil(n / 40) * 100 + n * .3, "know"], ["async def + time.sleep", n * 101, "stop"]];
    out.replaceChildren(hbars(rows, rows[2][1], v => fmt(v)));
    msg.textContent = T(`With ${n} people, the blocking way needs ${Math.round(rows[2][1] / rows[0][1])} times longer than await.`);
  };
  add(f, slider("People at the same time:", 2, 200, n, v => { n = v; draw(); }), out, msg);
  draw();
};

W["g10-map"] = f => {
  title(f, "A map of meaning", "Choose a question. The nearest texts by direction are found. The map is drawn by hand with two numbers; real models use hundreds.");
  const docs = [["Delivery inside Dhaka: 60 taka", 72, 21], ["Outside Dhaka: 120 taka", 82, 36], ["Return within 7 days", 40, 62], ["Refund by bKash", 58, 80], ["Open 10 am to 8 pm", 15, 76], ["Closed on Friday", 10, 90]];
  const asks = [["What does shipping cost?", 78, 27], ["Can I send it back?", 40, 70], ["When can I come?", 9.5, 58], ["Do you sell helicopters?", 88, 4]];
  const g = sv("svg", { viewBox: "0 0 640 330", class: "chart", style: "--w:640px", role: "img", "aria-label": T("A map of meaning") }), msg = live(), tabs = el("div", { className: "tabs" });
  const x = v => 30 + v * 4.6, y = v => 300 - v * 2.9, len = p => Math.hypot(p[1], p[2]), cos = (a, b) => (a[1] * b[1] + a[2] * b[2]) / len(a) / len(b);
  const pick = q => {
    [...tabs.children].forEach((b, i) => b.setAttribute("aria-pressed", asks[i] === q));
    const near = [...docs].sort((a, b) => cos(b, q) - cos(a, q)).slice(0, 2), best = cos(near[0], q);
    g.replaceChildren(...near.map(d => sv("line", { x1: x(0), y1: y(0), x2: x(d[1]), y2: y(d[2]), stroke: "var(--know)", "stroke-width": 2 })),
      sv("line", { x1: x(0), y1: y(0), x2: x(q[1]), y2: y(q[2]), stroke: "var(--cust)", "stroke-width": 3, "stroke-dasharray": "6 4" }),
      ...docs.flatMap(d => [sv("circle", { cx: x(d[1]), cy: y(d[2]), r: 7, fill: near.includes(d) ? "var(--know)" : "var(--sys)" }), sv("text", { x: x(d[1]) + 12, y: y(d[2]) + 4, class: near.includes(d) ? "v" : "" }, d[0])]),
      sv("circle", { cx: x(q[1]), cy: y(q[2]), r: 8, fill: "var(--cust)" }));
    msg.textContent = T(q === asks[3] ? "Something is always the nearest, also for a helicopter. The order alone never says: we don't know this." : `Nearest: ${near[0][0]}. Similarity ${best.toFixed(3)}.`);
  };
  asks.forEach(q => tabs.append(btn(q[0], () => pick(q))));
  add(f, tabs, el("div", { className: "scroll" }, g), el("div", { className: "legend" }, el("span", { className: "k-cust", textContent: "the question" }), el("span", { className: "k-know", textContent: "the two nearest texts" })), msg);
  pick(asks[0]);
};

document.querySelectorAll(".viz.widget").forEach(f => W[f.dataset.viz](f));
