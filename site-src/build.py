#!/usr/bin/env python3
"""Turn the lessons into a website in site/. Needs only Python itself."""

import html
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
KOTHOK = ROOT.parent / "kothok"
OUT = ROOT / "site"
W, H, ROW = 164, 58, 108
problems: list[str] = []
esc = html.escape

# Lessons whose picture is an interactive one, and extra ones after "Step by step"
PICTURE = {"10": "10-race", "13": "13-rls", "19": "19-chunk", "26": "26-budget", "27": "27-race",
           "32": "32-gates", "35": "35-budget", "37": "37-states"}
EXTRA = {"07": ["07-layers"], "21": ["21-releases"], "22": ["22-rrf"], "24": ["24-stream"],
         "26": ["26-percentiles"], "28": ["28-cache"]}
KINDS = {"k": "know", "c": "cust", "s": "sys", "a": "ai", "g": "good", "x": "stop"}


# ---------- animated diagrams ----------
def parse_visuals():
    out, cur = {}, None
    for no, raw in enumerate((SRC / "visuals.txt").read_text().splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        head, _, note = (x.strip() for x in line.partition(" | "))
        if line[0] == "@":
            key, title = line[1:].split(" ", 1)
            seq = title.startswith("seq ")
            cur = out[key] = {"id": key, "title": title[4:] if seq else title, "seq": seq,
                              "nodes": {}, "edges": [], "stories": []}
            continue
        op, rest = head.split(" ", 1)
        if op == "n":
            nid, c, r, kind, label = rest.split(" ", 4)
            a, _, b = label.partition(" / ")
            cur["nodes"][nid] = {"c": float(c), "r": float(r), "k": KINDS[kind], "a": a, "b": b}
        elif op == "p":
            nid, kind, label = rest.split(" ", 2)
            cur["nodes"][nid] = {"k": KINDS[kind], "a": label, "b": ""}
        elif op == "e":
            a, b, *route = rest.split()
            cur["edges"].append({"a": a, "b": b, "route": route[0] if route else "", "label": note})
        elif op == "m":
            pair, _, label = rest.partition(" ")
            a, b = pair.split(">")
            cur["edges"].append({"a": a, "b": b, "label": label})
            story(cur)["steps"].append({"e": [[len(cur["edges"]) - 1, 1]], "n": [a, b], "t": note})
        elif op == "c":
            cur["stories"].append({"name": rest, "steps": []})
        elif op == "s":
            story(cur)["steps"].append(step(cur, rest, note, no))
    return out


def story(v):
    if not v["stories"]:
        v["stories"].append({"name": "", "steps": []})
    return v["stories"][-1]


def step(v, rest, note, no):
    edges, nodes = [], []
    for part in rest.split():
        if part[0] == "+":
            nodes.append(part[1:])
            continue
        ids = part.split(">")
        nodes += ids
        for a, b in zip(ids, ids[1:]):
            for i, e in enumerate(v["edges"]):
                if (e["a"], e["b"]) == (a, b):
                    edges.append([i, 1])
                    break
                if (e["a"], e["b"]) == (b, a):
                    edges.append([i, -1])
                    break
            else:
                problems.append(f"visuals.txt:{no}: no line {a}>{b} in @{v['id']}")
    for n in nodes:
        if n not in v["nodes"]:
            problems.append(f"visuals.txt:{no}: unknown box {n}")
    return {"e": edges, "n": nodes, "t": note}


def rounded(pts, r=10):
    d = f"M{pts[0][0]:.0f} {pts[0][1]:.0f}"
    for p, q, s in zip(pts, pts[1:], pts[2:]):
        l1, l2 = abs(q[0] - p[0]) + abs(q[1] - p[1]), abs(s[0] - q[0]) + abs(s[1] - q[1])
        k = min(r, l1 / 2, l2 / 2)
        if k < 1:
            d += f"L{q[0]:.0f} {q[1]:.0f}"
            continue
        a = (q[0] - (q[0] - p[0]) / l1 * k, q[1] - (q[1] - p[1]) / l1 * k)
        b = (q[0] + (s[0] - q[0]) / l2 * k, q[1] + (s[1] - q[1]) / l2 * k)
        d += f"L{a[0]:.1f} {a[1]:.1f}Q{q[0]:.0f} {q[1]:.0f} {b[0]:.1f} {b[1]:.1f}"
    return d + f"L{pts[-1][0]:.0f} {pts[-1][1]:.0f}"


def draw_flow(v):
    N, E = v["nodes"], v["edges"]
    gap = max([56] + [len(e["label"]) * 6.6 + 22 for e in E if e["label"] and e["route"] not in ("up", "down")])
    pitch, m = W + gap, 34 if any(e["route"] in ("up", "down") for e in E) else 16
    for n in N.values():
        n["x"], n["y"] = 16 + n["c"] * pitch, m + n["r"] * ROW
        if len(n["a"]) * 7.9 > W - 10 or len(n["b"]) * 6.3 > W - 10:
            problems.append(f"@{v['id']}: text too long: {n['a']} / {n['b']}")
    # which side does each line use
    for e in E:
        a, b, r = N[e["a"]], N[e["b"]], e["route"]
        dc, dr = b["c"] - a["c"], b["r"] - a["r"]
        between = [n for n in N.values() if n is not a and n is not b]
        if r in ("up", "down"):
            e["sides"] = ("T", "T") if r == "up" else ("B", "B")
        elif r == "right":
            e["sides"] = ("R", "L") if dc > 0 else ("R", "L") if dc else ("R", "R")
        elif dr == 0:
            e["sides"] = ("R", "L") if dc > 0 else ("L", "R")
            if any(n["r"] == a["r"] and min(a["c"], b["c"]) < n["c"] < max(a["c"], b["c"]) for n in between):
                e["sides"], e["route"] = ("B", "B"), "down"
        elif abs(dc) < 1 and r != "z":
            e["sides"] = ("B", "T") if dr > 0 else ("T", "B")
        elif r == "tb":
            e["sides"] = ("B", "T") if dr > 0 else ("T", "B")
        elif r == "hv":
            e["sides"] = ("R" if dc > 0 else "L", "T" if dr > 0 else "B")
        elif r == "vh":
            e["sides"] = ("B" if dr > 0 else "T", "L" if dc > 0 else "R")
        else:
            e["sides"] = ("R", "L") if dc > 0 else ("L", "R")
    ports = {}
    for i, e in enumerate(E):
        for end, nid, other, side in ((0, e["a"], e["b"], e["sides"][0]), (1, e["b"], e["a"], e["sides"][1])):
            o = N[other]
            ports.setdefault((nid, side), []).append((o["c"] if side in "TB" else o["r"], i, end))
    pos = {}
    for (nid, side), lst in ports.items():
        n = N[nid]
        lst.sort()
        size = W if side in "TB" else H
        sp = min(16 if side in "LR" else 30, (size - 16) / max(1, len(lst)))
        for k, (_, i, end) in enumerate(lst):
            off = (k - (len(lst) - 1) / 2) * sp
            pos[i, end] = {"L": (n["x"], n["y"] + H / 2 + off), "R": (n["x"] + W, n["y"] + H / 2 + off),
                           "T": (n["x"] + W / 2 + off, n["y"]), "B": (n["x"] + W / 2 + off, n["y"] + H)}[side]
    # a straight line stays straight
    for i, e in enumerate(E):
        s, t = pos[i, 0], pos[i, 1]
        flat = set(e["sides"]) == {"L", "R"} and N[e["a"]]["r"] == N[e["b"]]["r"]
        tall = set(e["sides"]) == {"T", "B"} and N[e["a"]]["c"] == N[e["b"]]["c"]
        if flat:
            y = s[1] if len(ports[e["b"], e["sides"][1]]) < len(ports[e["a"], e["sides"][0]]) else t[1]
            pos[i, 0], pos[i, 1] = (s[0], y), (t[0], y)
        if tall:
            x = s[0] if len(ports[e["b"], e["sides"][1]]) < len(ports[e["a"], e["sides"][0]]) else t[0]
            pos[i, 0], pos[i, 1] = (x, s[1]), (x, t[1])
    lanes, svg_e, boxes = {}, [], []
    for i, e in enumerate(E):
        s, t = pos[i, 0], pos[i, 1]
        sa, sb = e["sides"]
        if e["route"] in ("up", "down"):
            k = lanes[e["route"]] = lanes.get(e["route"], 0) + 1
            y = min(s[1], t[1]) - 6 - 9 * k if e["route"] == "up" else max(s[1], t[1]) + 6 + 9 * k
            pts = [s, (s[0], y), (t[0], y), t]
        elif sa in "LR" and sb in "LR" and s[1] != t[1]:
            if sa == sb:
                x = max(s[0], t[0]) + 20
            else:
                key = (round(t[0]), sb)
                k = lanes[key] = lanes.get(key, 0) + 1
                x = t[0] + (-1 if sb == "L" else 1) * (14 + (k * 9) % int(gap - 24))
                if e["label"]:
                    x = t[0] + (-1 if sb == "L" else 1) * gap / 2
            pts = [s, (x, s[1]), (x, t[1]), t]
        elif sa in "LR" and sb in "TB":
            pts = [s, (t[0], s[1]), t]
        elif sa in "TB" and sb in "LR":
            pts = [s, (s[0], t[1]), t]
        elif s[0] != t[0] and s[1] != t[1]:
            k = lanes[e["b"], "tb"] = lanes.get((e["b"], "tb"), 0) + 1
            n = len(ports[e["b"], sb]) if e["route"] == "tb" else 1
            y = (s[1] + t[1]) / 2 + (k - (n + 1) / 2) * 11
            pts = [s, (s[0], y), (t[0], y), t]
        else:
            pts = [s, t]
        for p, q in zip(pts, pts[1:]):
            for nid, n in N.items():
                if nid in (e["a"], e["b"]):
                    continue
                if (max(p[0], q[0]) > n["x"] + 1 and min(p[0], q[0]) < n["x"] + W - 1
                        and max(p[1], q[1]) > n["y"] + 1 and min(p[1], q[1]) < n["y"] + H - 1):
                    problems.append(f"@{v['id']}: line {e['a']}>{e['b']} runs through box {nid}")
        svg_e.append(f'<path id="E{i}" class="edge" d="{rounded(pts)}" marker-end="url(#ah)"/>')
        if e["label"]:
            p, q = max(zip(pts, pts[1:]), key=lambda z: abs(z[0][0] - z[1][0]) + abs(z[0][1] - z[1][1]))
            lx, ly = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            w = len(e["label"]) * 6.6
            box = (lx - w / 2, ly - 8, lx + w / 2, ly + 8)
            for nid, n in N.items():
                if box[2] > n["x"] and box[0] < n["x"] + W and box[3] > n["y"] and box[1] < n["y"] + H:
                    problems.append(f"@{v['id']}: label '{e['label']}' covers box {nid}")
            for o, name in boxes:
                if box[2] > o[0] and box[0] < o[2] and box[3] > o[1] and box[1] < o[3]:
                    problems.append(f"@{v['id']}: labels '{e['label']}' and '{name}' overlap")
            boxes.append((box, e["label"]))
            svg_e.append(f'<text class="elabel" x="{lx:.0f}" y="{ly + 4:.0f}">{esc(e["label"])}</text>')
    svg_n = []
    for nid, n in N.items():
        two = bool(n["b"])
        svg_n.append(
            f'<g class="node k-{n["k"]}" data-n="{nid}" transform="translate({n["x"]:.0f} {n["y"]:.0f})">'
            f'<rect width="{W}" height="{H}" rx="9"/><path class="band" d="M0 9a9 9 0 0 1 9-9h-3a6 6 0 0 0-6 6v{H - 12}a6 6 0 0 0 6 6h3a9 9 0 0 1-9-9z"/>'
            f'<text x="{W / 2}" y="{H / 2 - 3 if two else H / 2 + 5}">{esc(n["a"])}</text>'
            + (f'<text class="sub" x="{W / 2}" y="{H / 2 + 15}">{esc(n["b"])}</text>' if two else "") + "</g>")
    w = 32 + max(n["x"] + W for n in N.values()) - 16
    h = m + max(n["y"] + H for n in N.values())
    return svg("".join(svg_e) + "".join(svg_n), w, h, v["title"])


def draw_seq(v):
    N, E = v["nodes"], v["edges"]
    gap, top, rh = 290 if len(N) == 3 else 236, 62, 46
    for i, n in enumerate(N.values()):
        n["x"] = 100 + i * gap
    h = top + rh * len(E) + 24
    parts = [f'<line class="life" x1="{n["x"]}" x2="{n["x"]}" y1="56" y2="{h - 8}"/>' for n in N.values()]
    for i, e in enumerate(E):
        y, x1, x2 = top + rh * i + 34, N[e["a"]]["x"], N[e["b"]]["x"]
        if x1 == x2:
            parts.append(f'<path id="E{i}" class="edge" d="M{x1} {y - 12}h26v14h-22" marker-end="url(#ah)"/>'
                         f'<text class="elabel left" x="{x1 + 34}" y="{y}">{esc(e["label"])}</text>')
        else:
            k = -1 if x2 > x1 else 1
            parts.append(f'<path id="E{i}" class="edge" d="M{x1 - k * 4} {y}L{x2 + k * 4} {y}" marker-end="url(#ah)"/>'
                         f'<text class="elabel" x="{(x1 + x2) / 2}" y="{y - 8}">{esc(e["label"])}</text>')
    for nid, n in N.items():
        parts.append(f'<g class="node k-{n["k"]}" data-n="{nid}" transform="translate({n["x"] - 82} 6)">'
                     f'<rect width="164" height="44" rx="9"/><text x="82" y="27">{esc(n["a"])}</text></g>')
    return svg("".join(parts), 200 + gap * (len(N) - 1), h, v["title"])


def svg(inner, w, h, title):
    return (f'<svg viewBox="0 0 {w:.0f} {h:.0f}" style="--w:{w:.0f}px" role="img" aria-label="{esc(title)}">'
            '<defs><marker id="ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
            '<path d="M0 .8 7 4 0 7.2z"/></marker></defs>' + inner + '<circle class="packet" r="7" cx="-20" cy="-20"/></svg>')


def viz(key, plain=""):
    text = f'<details class="plain"><summary>The same picture as text</summary>{plain}</details>' if plain else ""
    if key in VISUALS:
        v = VISUALS[key]
        pic = (draw_seq if v["seq"] else draw_flow)(json.loads(json.dumps(v)))
        pic = pic.replace('id="ah"', f'id="ah-{key}"').replace("url(#ah)", f"url(#ah-{key})")
        pic = re.sub(r'id="E(\d+)"', r'data-e="\1"', pic)
        kinds = {n["k"] for n in v["nodes"].values()}
        names = {"know": "knowledge", "cust": "people", "sys": "our programs", "ai": "AI models", "good": "✓ checked, good", "stop": "✕ stop or warning"}
        legend = "".join(f'<span class="k-{k}">{names[k]}</span>' for k in names if k in kinds)
        data = json.dumps(v["stories"], ensure_ascii=False).replace("<", "\\u003c")
        return (f'<figure class="viz flow" id="v-{key}"><figcaption>{esc(v["title"])}</figcaption>'
                f'<div class="scroll" tabindex="0" aria-label="Diagram, can be scrolled">{pic}</div><div class="legend">{legend}</div>'
                f'<script type="application/json">{data}</script>{text}</figure>')
    if key not in WIDGETS:
        problems.append(f"no visual called {key}")
    used.add(key)
    return f'<figure class="viz widget" data-viz="{key}"><noscript>This picture needs JavaScript.</noscript>{text}</figure>'


# ---------- small Markdown reader ----------
KW = {
    "python": r"\b(async|await|def|class|return|if|else|elif|for|in|not|and|or|try|except|finally|with|as|import|from|raise|None|True|False|lambda|yield|while)\b",
    "sql": r"\b(SELECT|FROM|WHERE|INSERT|INTO|VALUES|UPDATE|SET|DELETE|CREATE|TABLE|POLICY|ON|USING|AND|OR|JOIN|ORDER|BY|LIMIT|AS|ALTER|ENABLE|FORCE|ROW|LEVEL|SECURITY|GRANT|TO|WITH)\b",
    "js": r"\b(const|let|var|function|return|if|else|await|async|import|from|export|new|for|of|true|false|null)\b"}
KW |= {"ts": KW["js"], "tsx": KW["js"], "py": KW["python"], "bash": r"\b(docker|git|python3|curl|make|cp|cd|for|do|done|in)\b", "sh": r"\b(docker|git|python3|curl|make|cp|cd|if|then|fi|for|do|done)\b"}


def color(code, lang):
    if lang not in KW:
        return esc(code)
    cm = "--" if lang == "sql" else "//" if lang in ("js", "ts", "tsx") else "#"
    rx = re.compile(rf"(?P<c>(?<![\w:]){re.escape(cm)}.*)|(?P<s>\"\"\".*?\"\"\"|\"[^\"\n]*\"|'[^'\n]*')|(?P<k>{KW[lang]})", re.M)
    out, at = "", 0
    for m in rx.finditer(code):
        out += esc(code[at:m.start()]) + f'<i class="t{m.lastgroup if m.lastgroup in "csk" else "k"}">{esc(m.group())}</i>'
        at = m.end()
    return out + esc(code[at:])


def slug(t):
    return re.sub(r"[^\w]+", "-", re.sub(r"<[^>]+>|`", "", t).lower()).strip("-")


class Page:
    def __init__(self, src, out):
        self.src, self.out, self.heads, self.pic = src, out, [], None

    def inline(self, t):
        keep = []

        def hold(x):
            keep.append(x)
            return f"\0{len(keep) - 1}\0"

        t = re.sub(r"(`+)(.+?)\1", lambda m: hold(f"<code>{esc(m[2].strip())}</code>"), t)
        t = re.sub(r"(?<!\!)\[((?:[^\[\]]|\0\d+\0)+)\]\(((?:[^()\s]|\([^()\s]*\))+)\)", lambda m: hold(self.link(m[1], m[2])), t)
        t = re.sub(r"(?<![\"'>])(https?://[^\s<>)\0]+[^\s<>).,;:\0])", lambda m: hold(f'<a href="{esc(m[1])}" target="_blank" rel="noopener">{esc(m[1])}</a>'), t)
        t = esc(t, quote=False).replace("\\|", "|")
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<![\w*])\*(?!\s)([^*]+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
        while "\0" in t:
            t = re.sub(r"\0(\d+)\0", lambda m: keep[int(m[1])], t)
        return t

    def link(self, text, url):
        label = self.inline(text)
        if re.match(r"https?:", url):
            return f'<a href="{esc(url)}" target="_blank" rel="noopener">{label}</a>'
        path, _, frag = url.partition("#")
        if not path:
            return f'<a href="#{frag}">{label}</a>'
        target = (self.src.parent / path).resolve()
        if target in PAGES:
            return f'<a href="{rel(self.out, PAGES[target])}{"#" + frag if frag else ""}">{label}</a>'
        page = code_page(target)
        if not page:
            problems.append(f"{self.src.relative_to(ROOT)}: link to {path} not found")
            return label
        return f'<a class="file" href="{rel(self.out, page)}{"#" + frag if frag else ""}">{label}</a>'

    def blocks(self, lines):
        out, i = [], 0
        special = re.compile(r"^(#{1,5} |```|\||> ?|\s*([-*]|\d+\.) |<details|<!--|---+\s*$)")
        while i < len(lines):
            ln = lines[i]
            if not ln.strip():
                i += 1
            elif m := re.match(r"^\s*```(\w*)", ln):
                j = i + 1
                while j < len(lines) and not lines[j].strip().startswith("```"):
                    j += 1
                ind = len(ln) - len(ln.lstrip())
                code = "\n".join(x[ind:] for x in lines[i + 1:j])
                box = f'<div class="code{"" if m[1] else " draw"}"><pre><code>{color(code, m[1])}</code></pre></div>'
                if self.pic and not m[1]:
                    box, self.pic = viz(self.pic, box), None
                out.append(box)
                i = j + 1
            elif m := re.match(r"^(#{1,5}) (.*)", ln):
                n, t = len(m[1]), self.inline(m[2])
                if n > 1:
                    self.heads.append((n, t))
                    out.append(f'<h{n} id="{slug(t)}">{t}</h{n}>')
                i += 1
            elif m := re.match(r"^<!-- viz:([\w-]+) -->", ln):
                out.append(viz(m[1]))
                i += 1
            elif ln.startswith("<!--"):
                i += 1
            elif ln.startswith("<details"):
                j = i
                while "</details>" not in lines[j]:
                    j += 1
                m = re.search(r"<summary>(.*?)</summary>", ln)
                body = [lines[i][m.end():] if m else ""] + lines[i + 1:j] + [lines[j].replace("</details>", "")]
                out.append(f'<details class="ask"><summary>{self.inline(html.unescape(m[1]))}</summary><div>{self.blocks(body)}</div></details>')
                i = j + 1
            elif ln.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|?\s*$", lines[i + 1]):
                rows = []
                while i < len(lines) and lines[i].startswith("|"):
                    rows.append([c.strip() for c in re.split(r"(?<!\\)\|", lines[i].strip().strip("|") if not lines[i].strip().endswith("\\|") else lines[i].strip()[1:])])
                    i += 1
                th = "".join(f"<th>{self.inline(c)}</th>" for c in rows[0])
                tb = "".join("<tr>" + "".join(f"<td>{self.inline(c)}</td>" for c in r) + "</tr>" for r in rows[2:])
                head = f"<thead><tr>{th}</tr></thead>" if any(rows[0]) else ""
                out.append(f'<div class="table"><table>{head}<tbody>{tb}</tbody></table></div>')
            elif ln.startswith(">"):
                j = i
                while j < len(lines) and lines[j].startswith(">"):
                    j += 1
                out.append(f'<blockquote>{self.blocks([re.sub("^> ?", "", x) for x in lines[i:j]])}</blockquote>')
                i = j
            elif re.match(r"^---+\s*$", ln):
                out.append("<hr>")
                i += 1
            elif m := re.match(r"^(\s*)([-*]|\d+\.) ", ln):
                html_, i = self.list(lines, i)
                out.append(html_)
            else:
                j = i + 1
                while j < len(lines) and lines[j].strip() and not special.match(lines[j]):
                    j += 1
                out.append("<p>" + self.inline(" ".join(x.strip() for x in lines[i:j])) + "</p>")
                i = j
        return "\n".join(out)

    def list(self, lines, i):
        m = re.match(r"^(\s*)([-*]|\d+\.) ", lines[i])
        ind, num = len(m[1]), m[2][0].isdigit()
        items = []
        while i < len(lines):
            m = re.match(r"^(\s*)([-*]|\d+\.) (.*)", lines[i])
            if m and len(m[1]) == ind and m[2][0].isdigit() == num:
                items.append([m[3]])
                i += 1
            elif lines[i].strip() and len(lines[i]) - len(lines[i].lstrip()) > ind:
                items[-1].append(lines[i])
                i += 1
            elif not lines[i].strip() and i + 1 < len(lines) and re.match(r"^\s+\S", lines[i + 1]) and items:
                items[-1].append("")
                i += 1
            elif lines[i].strip() and not m and not re.match(r"^(#|```|\||<|>|---)", lines[i]) and lines[i - 1].strip():
                items[-1][0] += " " + lines[i].strip()
                i += 1
            else:
                break
        out = ""
        for it in items:
            body = it[1:]
            cut = min([len(x) - len(x.lstrip()) for x in body if x.strip()] or [0])
            inner = self.blocks([x[cut:] for x in body]) if body else ""
            t = it[0]
            lvl = {"🟢": "basic", "🟡": "medium", "🔴": "deep"}.get(t[:1])
            li = f'<li class="lvl {lvl}"><b class="tag">{lvl}</b> {self.inline(t[1:].strip())}{inner}</li>' if lvl else f"<li>{self.inline(t)}{inner}</li>"
            out += li
        tag = "ol" if num else "ul"
        return f"<{tag}>{out}</{tag}>", i


# ---------- pages ----------
def rel(a, b):
    return quote("../" * (len(Path(a).parts) - 1) + b)


def code_page(target):
    """Make a page that shows one file (or folder) from the projects."""
    if not target.exists() or not target.is_relative_to(ROOT.parent):
        return None
    if target.name.startswith(".env") and not target.name.endswith(".example"):
        problems.append(f"secret file is linked: {target.name}")
        return None
    name = str(target.relative_to(ROOT.parent))
    out = "code/" + re.sub(r"[^\w.-]+", "_", name) + ".html"
    if out not in CODE:
        if target.is_dir():
            body = "<ul class='files'>" + "".join(f"<li><code>{esc(f.name)}{'/' if f.is_dir() else ''}</code></li>" for f in sorted(target.iterdir()) if not f.name.startswith((".env", "__pycache__", ".git")) or f.name == ".env.example") + "</ul>"
        else:
            text = target.read_text(errors="replace")
            lang = {".py": "python", ".sql": "sql", ".js": "js", ".ts": "ts", ".tsx": "tsx", ".sh": "sh"}.get(target.suffix, "sh" if target.suffix in (".yml", ".yaml") else "")
            rows = color(text, lang).split("\n")
            body = '<div class="code src"><pre>' + "".join(f'<span id="L{i}" data-l="{i}">{r}</span>\n' for i, r in enumerate(rows, 1)) + "</pre></div>"
        CODE[out] = (name, body)
    return out


def shell(out, title, body, cls="", active=""):
    up = "../" * (len(Path(out).parts) - 1)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(re.sub('<[^>]+>', '', title))} · Learn Kothok</title><link rel="stylesheet" href="{up}style.css">
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script></head>
<body class="{cls}" data-up="{up}" data-page="{active}"><a class="skip" href="#main">Skip to the lesson</a>
<header class="top"><button id="menu" aria-expanded="false" aria-controls="route">Lessons</button><a class="brand" href="{up}index.html"><b lang="bn">কথক</b> Learn Kothok</a>
<button id="find">Search <kbd>/</kbd></button><button id="theme" aria-label="Change light or dark colours">Light / dark</button></header>
<nav id="route" aria-label="All lessons">{nav(up, active)}</nav><main id="main">{body}</main>
<dialog id="search"><input type="search" placeholder="Try: cache, RLS, bundle" aria-label="Search all lessons"><ul></ul></dialog>
<script src="{up}search.js" defer></script><script src="{up}app.js" defer></script><script src="{up}widgets.js" defer></script></body></html>"""


def nav(up, active):
    h = ""
    for name, items in GROUPS:
        inside = any(i[0] == active for i in items)
        h += f'<details{" open" if inside else ""}><summary>{esc(name)}<span class="n" data-count="{len(items)}"></span></summary><ol>'
        for key, title, href in items:
            h += f'<li data-key="{key}"{" class=here aria-current=page" if key == active else ""}><a href="{up}{quote(href)}">{esc(title)}</a></li>'
        h += "</ol></details>"
    return h


def title_of(p):
    return p.read_text().split("\n", 1)[0].lstrip("# ").strip()


def main():
    global VISUALS, WIDGETS, PAGES, GROUPS, CODE, used
    CODE, used, PAGES, GROUPS = {}, set(), {}, []
    VISUALS = parse_visuals()
    WIDGETS = set(re.findall(r'^W\["([\w-]+)"\]', (SRC / "widgets.js").read_text(), re.M))
    order = []
    syllabus = (ROOT / "SYLLABUS.md").read_text()
    names = re.findall(r"\*\*(Part \d: [^*]+)\*\*", syllabus)
    for n, folder in enumerate(sorted((ROOT / "lessons").iterdir())):
        items = []
        for p in sorted(folder.glob("*.md")):
            key = p.name[:2]
            title = re.sub(r"^Lesson \d+: ", "", title_of(p))
            items.append((key, title, f"lessons/{p.stem}.html"))
            PAGES[p] = items[-1][2]
            order.append((p, key, title, names[n]))
        GROUPS.append((names[n], items))
    items = []
    for p in sorted((ROOT / "deep-dives").glob("*.md")):
        title = re.sub(r"^Deep dive \d+: ", "", title_of(p))
        items.append((p.name[:2], title, f"deep/{p.stem}.html"))
        PAGES[p] = items[-1][2]
        order.append((p, p.name[:2], title, "Deep dives"))
    GROUPS.append(("Deep dives", items))
    items = []
    for f in ["reference/glossary.md", "reference/commands.md", "reference/decisions.md", "reference/dependencies.md",
              "reference/troubleshooting.md", "mini-kothok/README.md", "SYLLABUS.md", "PROGRESS.md", "BUILD-LOG.md"]:
        p = ROOT / f
        key = "r-" + (p.stem if p.stem != "README" else "mini").lower()
        items.append((key, title_of(p), f"reference/{key[2:]}.html"))
        PAGES[p] = items[-1][2]
        order.append((p, key, title_of(p), "Reference"))
    GROUPS.append(("Reference", items))
    PAGES[ROOT / "README.md"] = "index.html"

    shutil.rmtree(OUT, ignore_errors=True)
    index, files = [], {}
    for i, (p, key, title, group) in enumerate(order):
        out = PAGES[p]
        page, text = Page(p, out), p.read_text().split("\n", 1)[1]
        ref = key.startswith("r-")
        if not ref:
            text = re.split(r"\n---\n+(?=←)", text)[0]
        if key.isdigit():
            pic = PICTURE.get(key, key)
            at = text.find("## Picture")
            if at < 0:
                text = text.replace("\n## Step by step", f"\n## Picture\n\n<!-- viz:{pic} -->\n\n## Step by step", 1)
                body = page.blocks(text.split("\n"))
            else:
                body = page.blocks(text[:at].split("\n"))
                page.pic = pic
                body += page.blocks(text[at:].split("\n"))
                if page.pic:
                    problems.append(f"{p.name}: picture was not used")
            for x in EXTRA.get(key, []):
                m = list(re.finditer(r"<h2 id=\"step-by-step", body))
                nxt = re.search(r"<h2", body[m[-1].end():]) if m else None
                if not nxt:
                    problems.append(f"{p.name}: no place for {x}")
                    continue
                cut = m[-1].end() + nxt.start()
                body = body[:cut] + '<h2 id="try-it-here">Try it here</h2>' + viz(x) + body[cut:]
        else:
            body = page.blocks(text.split("\n"))
        prev, nxt = order[i - 1] if i else None, order[i + 1] if i + 1 < len(order) else None
        foot = "" if ref else f'<p class="finish"><button class="done" data-key="{key}">Mark this lesson as finished</button></p>'
        foot += '<nav class="pager" aria-label="Next and previous">' + (f'<a href="{rel(out, PAGES[prev[0]])}">← {esc(prev[2])}</a>' if prev else "<span></span>") + (f'<a class="next" href="{rel(out, PAGES[nxt[0]])}">{esc(nxt[2])} →</a>' if nxt else "") + "</nav>"
        num = f"Lesson {int(key)} of 45, {group}" if key.isdigit() else group
        files[out] = shell(out, title, f'<article><p class="where">{esc(num)}</p><h1>{esc(title)}</h1>{body}{foot}</article>', "ref" if ref else "lesson", key)
        plain = re.sub(r"\s+", " ", re.sub(r"[#*`|>\[\]]|\([^)]*\.md[^)]*\)|```\w*|<[^>]+>|[─│┌┐└┘├┤┬┴►▼▲◄█■▏▎]|-{3,}", " ", text))
        index.append({"t": title, "g": group, "u": out, "h": [re.sub("<[^>]+>", "", html.unescape(h)) for _, h in page.heads], "x": plain})
    gloss = re.findall(r"^\| ([^|]+?) \| ([^|]+?) \| (\d\d)", (ROOT / "reference/glossary.md").read_text(), re.M)
    links = {k: h for _, it in GROUPS for k, _, h in it}
    words = [{"w": w, "m": m, "u": links.get(n, "")} for w, m, n in gloss]
    files["index.html"] = shell("index.html", "Start", home(), "home")
    for out, (name, body) in CODE.items():
        files[out] = shell(out, name, f'<article class="wide"><p class="where">A file of the project, copied when this website was built</p><h1 class="path">{esc(name)}</h1>{body}</article>', "ref codepage")
    for out, text in files.items():
        (OUT / out).parent.mkdir(parents=True, exist_ok=True)
        (OUT / out).write_text(text)
    js = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    (OUT / "search.js").write_text(f"window.INDEX={js(index)};window.WORDS={js(words)};")
    for f in ("style.css", "app.js", "widgets.js"):
        shutil.copy(SRC / f, OUT / f)
    shutil.copytree(SRC / "fonts", OUT / "fonts")
    if missing := WIDGETS - used:
        problems.append(f"widgets never shown: {missing}")
    for x in problems:
        print("PROBLEM", x)
    print(f"{len(files)} pages, {len(VISUALS)} animated diagrams, {len(WIDGETS)} interactive pictures → {OUT}")
    return 1 if problems else 0


def home():
    lines = ""
    for name, items in GROUPS[:-1]:
        no, _, t = name.partition(": ")
        q = QUESTIONS.get(no, "Speed, loading, bundles, documents and connections, with real measurements.")
        stops = "".join(f'<li data-key="{k}"><a href="{quote(h)}">{esc(x)}</a></li>' for k, x, h in items)
        lines += f'<section class="part"><h3>{esc(t or no)}</h3><p>{esc(q)}</p><ol>{stops}</ol></section>'
    return f"""<div class="hero"><p class="ask-bn" lang="bn">ঢাকার ভিতরে ডেলিভারি চার্জ কত?</p>
<h1>Follow one question through the whole of Kothok</h1>
<p>A customer asks what delivery inside Dhaka costs. In about a second they get a true answer with its source. This course explains everything that happens in between: 45 lessons, 6 deep dives, and a small Kothok you can break and repair.</p>
<p class="go"><a class="btn" id="continue" href="{quote(GROUPS[0][1][0][2])}">Start with lesson 1</a> <a href="{quote(GROUPS[10][1][0][2])}">How fast is the API?</a> <a href="{quote(GROUPS[10][1][5][2])}">See every connection</a></p></div>
{viz("home")}
<h2>The route</h2><p class="lead">It follows the data: first how we build, then knowledge goes in, an answer comes out, it gets fast, it is proved right, and it reaches customers. Go from top to bottom.</p>
<div class="parts">{lines}</div>"""


QUESTIONS = {"Part 0": "What are we building?", "Part 1": "How does an idea become an issue, then code?",
             "Part 2": "How does it all start with one command?", "Part 3": "How does one request travel safely?",
             "Part 4": "How does a website become approved knowledge?", "Part 5": "How does a question become a true answer?",
             "Part 6": "How do we make it fast, and prove it?", "Part 7": "How do we prove the agent is right?",
             "Part 8": "How do real people use it, and how does it stay right?", "Part 9": "How does the whole system stay safe and alive?"}

if __name__ == "__main__":
    sys.exit(main())
