// Code walks: a map of the files, and the code of one or two files side by side
$$(".viz.walk").forEach((fig, nth) => {
  const { files, steps } = JSON.parse($("script", fig).textContent), stage = $(".stage", fig), map = $(".map", fig);
  const pane = id => $(`.pane[data-f="${id}"]`, stage), order = files.map(f => f[0]);
  let at = Math.min(window.WALK_AT?.[nth] ?? 0, steps.length - 1), only = null, timer = 0;

  // ---- the map: every file is a box, every call is an arrow
  const w = Math.max(132, ...files.map(f => Math.max(f[1].length * 8.1, wide(f[2]) * 6.9) + 22)), gap = 34, h = 50;
  const pairs = [...new Set(steps.filter(s => s.at.length > 1 && s.at[0][0] !== s.at[1][0]).map(s => s.at[0][0] + ">" + s.at[1][0]))].map(p => { const [a, b] = p.split(">").map(k => order.indexOf(k)); return { p, a, b, far: Math.abs(a - b) }; });
  const room = test => Math.max(0, ...pairs.filter(test).map(e => 12 + e.far * 13)), top = 6 + room(e => e.b > e.a && e.far > 1), W2 = files.length * (w + gap) - gap + 8, H2 = top + h + room(e => e.b < e.a && e.far > 1) + 8;
  const svg = sv("svg", { viewBox: `0 0 ${W2} ${H2}`, style: `--w:${W2}px;min-width:${Math.max(Math.min(W2, 730), Math.round(W2 * .8))}px`, role: "img", "aria-label": T("Map of the files") }), left = i => 4 + i * (w + gap);
  function wide(t) { return [...t].reduce((n, c) => n + (c >= "\u0980" && c <= "\u09ff" ? (/\p{M}/u.test(c) ? .4 : 1.15) : 1), 0); }
  pairs.forEach(e => {
    const f = e.b > e.a, y = top + h / 2 + (f ? -8 : 8), x1 = left(e.a), x2 = left(e.b), up = top - e.far * 13 - 4, down = top + h + e.far * 13 + 4;
    const d = e.far === 1 ? (f ? `M${x1 + w} ${y}L${x2 - 7} ${y}` : `M${x1} ${y}L${x2 + w + 7} ${y}`)
      : f ? `M${x1 + w * .62} ${top}C${x1 + w * .62} ${up} ${x2 + w * .38} ${up} ${x2 + w * .38} ${top - 6}` : `M${x1 + w * .38} ${top + h}C${x1 + w * .38} ${down} ${x2 + w * .62} ${down} ${x2 + w * .62} ${top + h + 6}`;
    svg.append(sv("path", { d, class: "edge", "data-p": e.p, "marker-end": `url(#wa-${fig.id})` }));
  });
  const defs = sv("defs"), mk = sv("marker", { id: "wa-" + fig.id, viewBox: "0 0 10 10", refX: 6, refY: 5, markerWidth: 9, markerHeight: 9, markerUnits: "userSpaceOnUse", orient: "auto" });
  mk.append(sv("path", { d: "M0 0L10 5L0 10z" })); defs.append(mk); svg.prepend(defs);
  files.forEach(([id, name, role], i) => {
    const g = sv("g", { class: "node k-sys", "data-n": id, tabindex: 0, role: "button" }), x = left(i);
    g.append(sv("rect", { x, y: top, width: w, height: h, rx: 7 }));
    const a = sv("text", { x: x + w / 2, y: top + 21, class: "mono" }), b = sv("text", { x: x + w / 2, y: top + 39, class: "sub" });
    a.textContent = name; b.textContent = role; g.append(a, b);
    g.onclick = () => { stop(); only = only === id ? null : id; show(); };
    g.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); g.onclick(); } };
    svg.append(g);
  });
  map.append(svg);

  // ---- what happens in this step
  const cap = el("p", { ariaLive: "polite" }), data = el("div", { className: "data" }, el("b", { textContent: "The values now" }), el("pre")), count = el("span", { className: "count" });
  const play = el("button", { className: "main" }), back = el("button", { textContent: "Back" }), next = el("button", { textContent: "Next" });
  stage.after(el("div", { className: "say" }, cap, data, el("div", { className: "ctl" }, play, back, next, count)));
  const wire = sv("svg", { class: "wire", "aria-hidden": "true" }), line = sv("path"), end = sv("circle", { r: 5 });
  wire.append(line, end); stage.append(wire);

  function show() {
    fig.dataset.at = at;
    const s = steps[at], ids = only ? [only] : [...new Set(s.at.map(x => x[0]))];
    $$(".hot,.far,.cut,.fold,.tall", fig).forEach(x => x.classList.remove("hot", "from", "to", "far", "cut", "fold", "tall"));
    svg.classList.add("on");
    $$(".pane", stage).forEach(p => { const i = ids.indexOf(p.dataset.f); p.hidden = i < 0; p.style.order = i; });
    stage.classList.toggle("two", ids.length > 1);
    ids.forEach(id => $(`[data-n="${id}"]`, svg).classList.add("hot"));
    if (!only) {
      s.at.forEach(([id, ls], i) => ls.forEach(l => $(`[data-l="${l}"]`, pane(id)).classList.add("hot", i ? "to" : "from")));
      if (s.at.length > 1) $(`[data-p="${s.at[0][0]}>${s.at[1][0]}"]`, svg)?.classList.add("hot");
      // calling and called code in the same file, far apart: hide the lines between
      const one = s.at.length > 1 && ids.length < 2 ? $("pre", pane(ids[0])) : null;
      if (one) { const all = $$("[data-l]", one), hot = all.map((x, i) => x.classList.contains("hot") ? i : -1).filter(i => i >= 0); let was = false;
        const tall = () => { const a = all[hot[0]], z = all[hot.at(-1)]; return z.offsetTop + z.offsetHeight - a.offsetTop > one.clientHeight - 20; };
        for (let r = 4; r >= 0 && tall(); r--) { was = false; one.classList.add("fold"); all.forEach((x, i) => { const near = hot.some(k => Math.abs(k - i) <= r); x.classList.toggle("far", !near); x.classList.toggle("cut", near && i > 0 && (was || +x.dataset.l !== +all[i - 1].dataset.l + 1)); was = !near; }); } }
      ids.forEach(id => { const pre = $("pre", pane(id)), hot = $$(".hot", pre), a = hot[0], z = hot.at(-1); pre.classList.toggle("tall", z.offsetTop + z.offsetHeight - a.offsetTop > pre.clientHeight - 10); pre.scrollTop = Math.max(0, (a.offsetTop + z.offsetTop + z.offsetHeight) / 2 - pre.clientHeight / 2); });
    }
    cap.textContent = only ? T("All the code of this file that the walk uses. Click the box again to go on.") : s.t;
    data.hidden = !!only || !s.d; $("pre", data).textContent = s.d.replaceAll("\\n", "\n");
    count.textContent = T(`Step ${at + 1} of ${steps.length}`);
    back.disabled = at < 1; next.disabled = at >= steps.length - 1;
    play.textContent = T(timer ? "Pause" : at >= steps.length - 1 ? "Play again" : "Play");
    const n = $(`[data-n="${ids.at(-1)}"]`, svg), r = n.getBoundingClientRect(), v = map.getBoundingClientRect();
    if (map.scrollWidth > map.clientWidth + 4) map.scrollBy({ left: r.left - v.left - (v.width - r.width) / 2 });
    join();
  }
  // the line from the calling code to the called code
  function join() {
    const s = steps[at], two = !only && s.at.length > 1 && s.at[0][0] !== s.at[1][0];
    wire.style.display = two ? "" : "none";
    if (!two) return;
    const o = stage.getBoundingClientRect(), spot = ([id, ls]) => {
      const box = $("pre", pane(id)).getBoundingClientRect(), a = $(`[data-l="${ls[0]}"]`, pane(id)).getBoundingClientRect(), z = $(`[data-l="${ls.at(-1)}"]`, pane(id)).getBoundingClientRect();
      return { l: box.left - o.left, r: box.right - o.left, y: Math.min(box.bottom - 6, Math.max(box.top + 6, (a.top + z.bottom) / 2)) - o.top };
    }, a = spot(s.at[0]), b = spot(s.at[1]), beside = b.l > a.r - 5;
    line.setAttribute("d", beside ? `M${a.r - 8} ${a.y}C${a.r + 26} ${a.y} ${b.l - 26} ${b.y} ${b.l + 4} ${b.y}` : `M${a.r - 9} ${a.y}L${b.r - 9} ${b.y}`);
    end.setAttribute("cx", beside ? b.l + 4 : b.r - 9); end.setAttribute("cy", b.y);
    if (!calm) { const n = line.getTotalLength(); line.style.setProperty("--n", n); line.classList.remove("run"); void line.getBoundingClientRect(); line.classList.add("run"); }
  }
  const still = () => { line.classList.remove("run"); joinQuiet(); };
  function joinQuiet() { const c = line.classList; join(); c.remove("run"); }
  function stop() { clearTimeout(timer); timer = 0; }
  const later = () => { timer = setTimeout(() => { if (at >= steps.length - 1) { stop(); return show(); } at++; later(); show(); }, 2200 + steps[at].t.length * 45); };
  play.onclick = () => { only = null; if (timer) stop(); else { if (at >= steps.length - 1) at = 0; later(); } show(); };
  next.onclick = () => { stop(); only = null; at++; show(); };
  back.onclick = () => { stop(); only = null; at--; show(); };
  $$("pre.code-in", stage).forEach(p => p.addEventListener("scroll", still, { passive: true }));
  new ResizeObserver(still).observe(stage);
  show();
});
