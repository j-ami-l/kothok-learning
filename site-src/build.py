#!/usr/bin/env python3
"""Turn the lessons into a website in site/. Needs only Python itself."""

import html
import json
import re
import shutil
import sys
import unicodedata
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
# Everything the builder itself writes on a page, in both languages
TEXT = {
    "en": {"dir": "", "picture": "## Picture", "steps": "step-by-step", "step_h": "\n## Step by step", "lesson": r"^Lesson \d+: ", "deep": r"^Deep dive \d+: ",
           "try": "Try it here", "plain": "The same picture as text", "script": "This picture needs JavaScript.", "scroll": "Diagram, can be scrolled",
           "names": {"know": "knowledge", "cust": "people", "sys": "our programs", "ai": "AI models", "good": "✓ checked, good", "stop": "✕ stop or warning"},
           "full": "Open the full file", "sim": "example file", "levels": {"basic": "basic", "medium": "medium", "deep": "deep"}, "done": "Mark this lesson as finished", "pager": "Next and previous",
           "where": "Lesson {} of 45, {}", "dives": "Deep dives", "guides": "Tool guides: zero to deep", "guide": r"^Guide \d+: ", "ref": "Reference", "start": "Start", "site": "Learn Kothok", "skip": "Skip to the lesson",
           "menu": "Lessons", "search": "Search", "theme": "Light / dark", "theme_l": "Change light or dark colours", "all": "All lessons",
           "hint": "Try: cache, RLS, bundle", "search_l": "Search all lessons", "road": "The beginner's road", "stage": "stage {}, next is"},
    "bn": {"dir": "bn/", "picture": "## ছবি", "steps": "ধাপে-ধাপে", "step_h": "\n## ধাপে ধাপে", "lesson": r"^পাঠ \d+: ", "deep": r"^গভীরে \d+: ",
           "try": "এখানেই চেষ্টা করুন", "plain": "একই ছবি, লেখা দিয়ে (ইংরেজি)", "script": "এই ছবির জন্য JavaScript লাগে।", "scroll": "ছবি, পাশে সরানো যায়",
           "names": {"know": "জ্ঞান", "cust": "মানুষ", "sys": "আমাদের প্রোগ্রাম", "ai": "AI মডেল", "good": "✓ যাচাই করা, ভালো", "stop": "✕ থামা বা সতর্কতা"},
           "full": "পুরো ফাইল দেখুন", "sim": "উদাহরণ ফাইল", "levels": {"basic": "সহজ", "medium": "মাঝারি", "deep": "গভীর"}, "done": "এই পাঠ শেষ হয়েছে", "pager": "আগের আর পরের",
           "where": "45 পাঠের {} নম্বর, {}", "dives": "আরও গভীরে", "guides": "টুলের গাইড: শূন্য থেকে গভীর", "guide": r"^গাইড \d+: ", "ref": "সহায়ক পাতা (ইংরেজি)", "start": "শুরু", "site": "Kothok শিখুন", "skip": "সরাসরি পাঠে যান",
           "menu": "পাঠ", "search": "খুঁজুন", "theme": "রং", "theme_l": "আলো বা অন্ধকার রং বাছুন", "all": "সব পাঠ",
           "hint": "যেমন: cache, RLS, bundle", "search_l": "সব পাঠে খুঁজুন", "road": "নতুনদের পথ", "stage": "পর্ব {}, এরপর"}}
PARTS_BN = {"Part 0": "পুরো ছবিটা", "Part 1": "পরিকল্পনা আর Git", "Part 2": "Docker", "Part 3": "Backend", "Part 4": "জ্ঞান ভেতরে যায়",
            "Part 5": "উত্তর বের হয়", "Part 6": "Latency", "Part 7": "যাচাই", "Part 8": "কাস্টমারের কাছে পৌঁছানো", "Part 9": "চালু করা"}
LANG = "en"
ROAD_AT = 7  # the part "The road" in guide 0
ROAD = {}  # language: pages in the order of guide 0, with their stage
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


def bangla(base):
    """The same diagrams with the texts of visuals-bn.txt."""
    out, words, texts, cur = json.loads(json.dumps(base)), {}, {}, None
    for line in (SRC / "visuals-bn.txt").read_text().splitlines():
        if line.startswith("= "):
            a, _, b = line[2:].partition(" | ")
            words[a.strip()] = b.strip()
        elif line.startswith("@"):
            key, title = line[1:].split(" ", 1)
            cur = texts[key] = {"title": title, "c": [], "s": []}
        elif line[:2] in ("c ", "s "):
            cur[line[0]].append(line[2:].strip())
    unused = set(words)
    for key, v in out.items():
        t = texts.get(key, {"title": "", "c": [], "s": []})
        names, steps = [x for x in v["stories"] if x["name"]], [x for st in v["stories"] for x in st["steps"]]
        if len(names) != len(t["c"]) or len(steps) != len(t["s"]):
            problems.append(f"visuals-bn.txt @{key}: {len(t['c'])} stories and {len(t['s'])} steps, but English has {len(names)} and {len(steps)}")
            continue
        v["title"] = t["title"]
        for x, b in zip(names, t["c"]):
            x["name"] = b
        for x, b in zip(steps, t["s"]):
            x["t"] = b
        for x, f in [(n, f) for n in v["nodes"].values() for f in "ab"] + [(e, "label") for e in v["edges"]]:
            unused.discard(x[f])
            x[f] = words.get(x[f], x[f])
    if unused:
        problems.append(f"visuals-bn.txt: words not found in English: {sorted(unused)}")
    return out


def wide(t, px):
    """About how wide a text is. Bangla signs above and below a letter need no room."""
    n = 0
    for c in t:
        kind = unicodedata.category(c)
        n += 1 if c < "\u0980" or c > "\u09ff" else 0 if kind == "Mn" else 0.5 if kind == "Mc" else 1.15
    return n * px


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
    gap = max([56] + [wide(e["label"], 6.6) + 22 for e in E if e["label"] and e["route"] not in ("up", "down")])
    pitch, m = W + gap, 34 if any(e["route"] in ("up", "down") for e in E) else 16
    for n in N.values():
        n["x"], n["y"] = 16 + n["c"] * pitch, m + n["r"] * ROW
        if wide(n["a"], 7.9) > W - 10 or wide(n["b"], 6.3) > W - 10:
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
            w = wide(e["label"], 6.6)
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
    last = max([wide(e["label"], 6.6) - 50 for e in E if e["a"] == e["b"] == list(N)[-1]] + [0])  # room for a label at the right edge
    return svg("".join(parts), 200 + max(last, 0) + gap * (len(N) - 1), h, v["title"])


def svg(inner, w, h, title):
    return (f'<svg viewBox="0 0 {w:.0f} {h:.0f}" style="--w:{w:.0f}px" role="img" aria-label="{esc(title)}">'
            '<defs><marker id="ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
            '<path d="M0 .8 7 4 0 7.2z"/></marker></defs>' + inner + '<circle class="packet" r="7" cx="-20" cy="-20"/></svg>')


# ---------- code walks: real files side by side, step by step ----------
LANGS = {".py": "python", ".sql": "sql", ".js": "js", ".ts": "ts", ".tsx": "tsx", ".sh": "sh", ".yml": "sh", ".yaml": "sh"}


def code_lines(text, suffix):
    """Coloured code as a list of lines. A string over several lines is closed and opened again."""
    out, opened = [], ""
    for ln in color(text, LANGS.get(suffix, "")).split("\n"):
        ln = opened + ln
        opened = (re.findall(r'<i class="t\w">', ln) or [""])[-1] if ln.count("<i ") > ln.count("</i>") else ""
        out.append(ln + ("</i>" if opened else ""))
    return out


def parse_walks():
    out, cur, made = {}, None, None
    for no, raw in enumerate((SRC / "walks.txt").read_text().splitlines(), 1):
        def find(lines, text, start=0, among=None):
            for i in range(start, len(lines)):
                if text in lines[i] and (among is None or i + 1 in among):
                    return i
            problems.append(f"walks.txt:{no}: not found in the file: {text}")
            return start
        if raw.startswith(">") and made:
            made["text"].append(raw[2:])
            made["shown"] = [(1, len(made["text"]))]
            continue
        made = None
        if not raw.strip() or raw.startswith("#"):
            continue
        op, rest = raw.split(" ", 1)
        if raw[0] == "@":
            cur = out[op[1:]] = {"title": rest, "files": {}, "steps": []}
        elif op == "x":
            key, rest = rest.split(" ", 1)
            name, role = rest.split(" | ")
            made = cur["files"][key] = {"name": name, "role": role, "path": None, "text": [], "shown": []}
        elif op == "f":
            key, rest = rest.split(" ", 1)
            path, role, ranges = rest.split(" | ", 2)
            path = KOTHOK / path[2:] if path.startswith("k:") else ROOT / path
            if not path.is_file():
                problems.append(f"walks.txt:{no}: no file {path}")
                continue
            # Notes for the checking tools only distract here
            lines = [re.sub(r"\s+# (noqa: \w+|type: ignore\S*)$", "", x) for x in path.read_text().splitlines()]
            shown, at = [], 0
            for r in ranges.split(" ;; "):
                a, dots, b = r.partition(" .. ")
                i = find(lines, a.strip(), at)
                j = find(lines, b.strip(), i) if dots else i
                shown.append((i + 1, j + 1))
                at = j + 1
            cur["files"][key] = {"name": path.name, "role": role, "path": path, "text": lines, "shown": shown}
        elif op == "s":
            where, _, data = rest.partition(" || ")
            ends = []
            for part in where.split(" >> "):
                key, _, text = part.partition(":")
                f = cur["files"].get(key)
                if not f:
                    problems.append(f"walks.txt:{no}: unknown file {key}")
                    continue
                text, more = (m[1], int(m[2])) if (m := re.match(r"(.*) \+(\d+)$", text)) else (text, 0)
                among = {n for a, b in f["shown"] for n in range(a, b + 1)}
                i = find(f["text"], text.strip(), 0, among) + 1
                ends.append([key, [n for n in range(i, i + more + 1) if n in among]])
            cur["steps"].append({"at": ends, "d": data.strip(), "t": ""})
        elif op == "t":
            cur["steps"][-1]["t"] = rest.strip()
        else:
            problems.append(f"walks.txt:{no}: cannot read this line")
    for w in out.values():  # two files with the same name also show their folder
        names = [f["name"] for f in w["files"].values()]
        for f in w["files"].values():
            if names.count(f["path"].name if f["path"] else f["name"]) > 1:
                f["name"] = f"{f['path'].parent.name}/{f['path'].name}"
    return out


def bangla_walks(base):
    """The same walks with the titles, roles and captions of walks-bn.txt."""
    out, texts, cur = {k: {**w, "files": {i: dict(f) for i, f in w["files"].items()}, "steps": [dict(x) for x in w["steps"]]} for k, w in base.items()}, {}, None
    for ln in (SRC / "walks-bn.txt").read_text().splitlines():
        if ln.startswith("@"):
            key, title = ln[1:].split(" ", 1)
            cur = texts[key] = {"title": title, "f": [], "t": []}
        elif ln[:2] in ("f ", "t "):
            cur[ln[0]].append(ln[2:].strip())
    for key, w in out.items():
        x = texts.get(key, {"title": "", "f": [], "t": []})
        if len(x["f"]) != len(w["files"]) or len(x["t"]) != len(w["steps"]):
            problems.append(f"walks-bn.txt @{key}: {len(x['f'])} files and {len(x['t'])} steps, but English has {len(w['files'])} and {len(w['steps'])}")
            continue
        w["title"] = x["title"]
        for f, role in zip(w["files"].values(), x["f"]):
            f["role"] = role
        for st, cap in zip(w["steps"], x["t"]):
            st["t"] = cap
    return out


def draw_walk(key):
    w, x, panes = WALKS[key], TEXT[LANG], ""
    for i, f in w["files"].items():
        rows = code_lines("\n".join(f["text"]), Path(f["name"]).suffix)
        body = ""
        for n, (a, b) in enumerate(f["shown"]):
            part = rows[a - 1:b]
            ind = min((len(t) - len(t.lstrip()) for t in f["text"][a - 1:b] if t.strip()), default=0)
            body += '<span class="gap">⋯</span>' if n or a > 1 and f["path"] else ""
            for no, (row, src) in enumerate(zip(part, f["text"][a - 1:b]), a):
                pad = max(0, len(src) - len(src.lstrip()) - ind)
                body += f'<span data-l="{no}" style="--i:{pad}">{re.sub(r"^((?:<i class=.t[a-z].>)?) +", r"\1", row)}</span>'
        link = ""
        if f["path"]:
            link = f'<a href="@@UP@@{code_page(f["path"])}#L{f["shown"][0][0]}">{x["full"]}</a>'
        else:
            link = f'<em>{x["sim"]}</em>'
        panes += f'<section class="pane" data-f="{i}"><header><b>{esc(f["name"])}</b> <span>{esc(f["role"])}</span>{link}</header><pre class="code-in">{body}</pre></section>'
    data = json.dumps({"files": [[i, f["name"], f["role"]] for i, f in w["files"].items()], "steps": w["steps"]}, ensure_ascii=False).replace("<", "\\u003c")
    return (f'<figure class="viz walk" id="v-{key}"><figcaption>{esc(w["title"])}</figcaption><div class="scroll map" tabindex="0" aria-label="{x["scroll"]}"></div>'
            f'<div class="stage">{panes}</div><script type="application/json">{data}</script></figure>')


def viz(key, plain=""):
    if key in WALKS:
        used.add(key)
        return draw_walk(key)
    text = f'<details class="plain"><summary>{TEXT[LANG]["plain"]}</summary>{plain}</details>' if plain else ""
    if key in VISUALS:
        v = VISUALS[key]
        pic = (draw_seq if v["seq"] else draw_flow)(json.loads(json.dumps(v)))
        pic = pic.replace('id="ah"', f'id="ah-{key}"').replace("url(#ah)", f"url(#ah-{key})")
        pic = re.sub(r'id="E(\d+)"', r'data-e="\1"', pic)
        kinds = {n["k"] for n in v["nodes"].values()}
        names = TEXT[LANG]["names"]
        legend = "".join(f'<span class="k-{k}">{names[k]}</span>' for k in names if k in kinds)
        data = json.dumps(v["stories"], ensure_ascii=False).replace("<", "\\u003c")
        return (f'<figure class="viz flow" id="v-{key}"><figcaption>{esc(v["title"])}</figcaption>'
                f'<div class="scroll" tabindex="0" aria-label="{TEXT[LANG]["scroll"]}">{pic}</div><div class="legend">{legend}</div>'
                f'<script type="application/json">{data}</script>{text}</figure>')
    if key not in WIDGETS:
        problems.append(f"no visual called {key}")
    used.add(key)
    return f'<figure class="viz widget" data-viz="{key}"><noscript>{TEXT[LANG]["script"]}</noscript>{text}</figure>'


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
    return re.sub(r"[^\w\u0980-\u09ff]+", "-", re.sub(r"<[^>]+>|`", "", t).lower()).strip("-")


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
            li = f'<li class="lvl {lvl}"><b class="tag">{TEXT[LANG]["levels"][lvl]}</b> {self.inline(t[1:].strip())}{inner}</li>' if lvl else f"<li>{self.inline(t)}{inner}</li>"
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
            rows = code_lines(text, target.suffix)
            body = '<div class="code src"><pre>' + "".join(f'<span id="L{i}" data-l="{i}">{r}</span>\n' for i, r in enumerate(rows, 1)) + "</pre></div>"
        CODE[out] = (name, body)
    return out


def shell(out, title, body, cls="", active=""):
    up, x = "../" * (len(Path(out).parts) - 1), TEXT[LANG]
    # The same page in the other language, or that language's start page
    other = "en" if LANG == "bn" else "bn"
    twin = (out[3:] if LANG == "bn" else "bn/" + out) if cls in ("lesson", "home") else "bn/index.html"
    switch = f'<a class="lang" href="{up}{quote(twin)}" lang="{other}" hreflang="{other}">{"English" if other == "en" else "বাংলা"}</a>'
    words = f'<script src="{up}bn.js" defer></script>' if LANG == "bn" else ""
    walk = f'<script src="{up}walks.js" defer></script>' if 'class="viz walk"' in body else ""
    body = body.replace("@@UP@@", up)
    return f"""<!doctype html><html lang="{LANG}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(re.sub('<[^>]+>', '', title))} · {x["site"]}</title><link rel="stylesheet" href="{up}style.css">
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script></head>
<body class="{cls}" data-up="{up}" data-page="{active}"><a class="skip" href="#main">{x["skip"]}</a>
<header class="top"><button id="menu" aria-expanded="false" aria-controls="route">{x["menu"]}</button><a class="brand" href="{up}{x["dir"]}index.html"><b lang="bn">কথক</b> {x["site"]}</a>
{switch}<button id="find">{x["search"]} <kbd>/</kbd></button><button id="theme" aria-label="{x["theme_l"]}">{x["theme"]}</button></header>
<nav id="route" aria-label="{x["all"]}">{nav(up, active)}</nav><main id="main">{body}</main>
<dialog id="search"><input type="search" placeholder="{x["hint"]}" aria-label="{x["search_l"]}"><ul></ul></dialog>
<script src="{up}{x["dir"]}search.js" defer></script>{words}<script src="{up}app.js" defer></script><script src="{up}widgets.js" defer></script>{walk}</body></html>"""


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
    global VISUALS, WALKS, WIDGETS, PAGES, GROUPS, CODE, LANG, used
    CODE, used, PAGES = {}, set(), {}
    english, walks = parse_visuals(), parse_walks()
    WIDGETS = set(re.findall(r'^W\["([\w-]+)"\]', (SRC / "widgets.js").read_text(), re.M))
    names = re.findall(r"\*\*(Part \d: [^*]+)\*\*", (ROOT / "SYLLABUS.md").read_text())
    same_files()
    # First know every page, so that all links can be found
    plans = {}
    for lang in ("en", "bn"):
        LANG = lang
        plans[lang] = plan(names)
    PAGES[ROOT / "README.md"] = "index.html"
    shutil.rmtree(OUT, ignore_errors=True)
    files, scripts = {}, {}
    for lang in ("en", "bn"):
        LANG = lang
        VISUALS = english if lang == "en" else bangla(english)
        WALKS = walks if lang == "en" else bangla_walks(walks)
        order, GROUPS = plans[lang]
        ROAD[lang] = road(order)
        index = [make(files, order, i) for i in range(len(order))]
        files[TEXT[lang]["dir"] + "index.html"] = shell(TEXT[lang]["dir"] + "index.html", TEXT[lang]["start"], home(), "home")
        keys = {q.resolve(): k for q, k, _, _ in order}
        scripts[TEXT[lang]["dir"] + "search.js"] = (index, glossary(), [keys[q] for _, q in ROAD[lang]])
    LANG = "en"
    GROUPS = plans["en"][1]
    for out, (name, body) in CODE.items():
        files[out] = shell(out, name, f'<div class="goback"><a href="@@UP@@index.html">← All lessons</a></div><article class="wide"><p class="where">A file of the project, copied when this website was built</p><h1 class="path">{esc(name)}</h1>{body}</article>', "ref codepage")
    js = lambda x: unicodedata.normalize("NFC", json.dumps(x, ensure_ascii=False).replace("</", "<\\/"))
    for out, (index, words, way) in scripts.items():
        files[out] = f"window.INDEX={js(index)};window.WORDS={js(words)};window.ROAD={js(list(dict.fromkeys(way)))};"
    for out, text in files.items():
        (OUT / out).parent.mkdir(parents=True, exist_ok=True)
        (OUT / out).write_text(text)
    for f in ("style.css", "app.js", "widgets.js", "walks.js", "bn.js"):
        shutil.copy(SRC / f, OUT / f)
    shutil.copytree(SRC / "fonts", OUT / "fonts")
    if missing := set(walks) - used:
        problems.append(f"code walks never shown: {missing}")
    if missing := WIDGETS - used:
        problems.append(f"widgets never shown: {missing}")
    for x in dict.fromkeys(problems):
        print("PROBLEM", x)
    print(f"{len(files) - len(scripts)} pages in 2 languages, {len(english)} animated diagrams, {len(WIDGETS)} interactive pictures, {len(walks)} code walks → {OUT}")
    return 1 if problems else 0


def same_files():
    """Every lesson must have a Bangla twin with the same parts, code and links."""
    def shape(p):
        t = re.split(r"\n---\n+(?=←|\[Syllabus\])", p.read_text())[0]  # the website makes its own next/back links
        code = re.findall(r"^( *```.*?^ *```)", t, re.S | re.M)
        t = re.sub(r"^ *```.*?^ *```", "", t, flags=re.S | re.M)
        links = [Path(u.split("#")[0]).name for u in re.findall(r"\]\(([^)\s]+)\)", t)]
        return {"headings": len(re.findall(r"^#+ ", t, re.M)), "table rows": len(re.findall(r"^\|", t, re.M)), "questions": t.count("<details>"),
                "steps": len(re.findall(r"^\*\*\d+\. ", t, re.M)), "pictures": re.findall(r"<!-- viz:\S+", t), "code blocks": sorted(code), "links": sorted(links)}

    for folder in ("lessons", "deep-dives", "guides"):
        en, bn = ({p.relative_to(base): p for p in (base / folder).rglob("*.md")} for base in (ROOT, ROOT / "bn"))
        for k in sorted(en.keys() ^ bn.keys()):
            problems.append(f"{k}: exists in only one language")
        for k in sorted(en.keys() & bn.keys()):
            a, b = shape(en[k]), shape(bn[k])
            bad = [x for x in a if a[x] != b[x]]
            if bad:
                problems.append(f"bn/{k}: not the same as English: {', '.join(bad)}")


def plan(names):
    """All pages of one language, in reading order, and the menu."""
    x, order, groups = TEXT[LANG], [], []
    base = ROOT / x["dir"]
    for n, folder in enumerate(sorted((base / "lessons").iterdir())):
        no = names[n].split(":")[0]
        name, items = names[n] if LANG == "en" else f"{no}: {PARTS_BN[no]}", []
        for p in sorted(folder.glob("*.md")):
            title = re.sub(x["lesson"], "", title_of(p))
            items.append((p.name[:2], title, f"{x['dir']}lessons/{p.stem}.html"))
            PAGES[p] = items[-1][2]
            order.append((p, p.name[:2], title, name))
        groups.append((name, items))
    for folder, name, title_re, out in (("deep-dives", x["dives"], x["deep"], "deep"), ("guides", x["guides"], x["guide"], "guides")):
        items = []
        for p in sorted((base / folder).glob("*.md")):
            key, title = p.name.split("-")[0], re.sub(title_re, "", title_of(p))
            items.append((key, title, f"{x['dir']}{out}/{p.stem}.html"))
            PAGES[p] = items[-1][2]
            order.append((p, key, title, name))
        groups.append((name, items))
    items = []
    for f in ["reference/glossary.md", "reference/commands.md", "reference/decisions.md", "reference/dependencies.md",
              "reference/troubleshooting.md", "mini-kothok/README.md", "SYLLABUS.md", "PROGRESS.md", "BUILD-LOG.md"]:
        p = ROOT / f
        key = "r-" + (p.stem if p.stem != "README" else "mini").lower()
        items.append((key, title_of(p), f"reference/{key[2:]}.html"))
        PAGES[p] = items[-1][2]
        order.append((p, key, title_of(p), x["ref"]))
    groups.append((x["ref"], items))
    return order, groups


def road(order):
    """The order of guide 0: [(stage, page)]. A page may come twice."""
    p = ROOT / TEXT[LANG]["dir"] / "guides/g00-road.md"
    out = []
    for no, part in enumerate(re.split(r"\n### ", p.read_text().split("\n## ")[ROAD_AT])[1:], 1):
        out += [(no, (p.parent / u).resolve()) for u in re.findall(r"^\| \[[^\]]+\]\(([^)]+)\)", part, re.M)]
    if missing := [q.name for q, k, _, _ in order if not k.startswith("r-") and k != "g00" and q.resolve() not in {x for _, x in out}]:
        problems.append(f"guide 0 ({LANG}) forgets: {', '.join(missing)}")
    return out


def road_line(p, out, titles):
    """Where the beginner's road goes from this page."""
    way, x, bits = ROAD[LANG], TEXT[LANG], []
    for i, (no, q) in enumerate(way):
        if q == p.resolve() and i + 1 < len(way):
            n = way[i + 1][1]
            bits.append(f'{x["stage"].format(no)} <a href="{rel(out, PAGES[titles[n][0]])}">{esc(titles[n][1])}</a>')
    home_ = f'<a href="{rel(out, x["dir"] + "guides/g00-road.html")}">{x["road"]}</a>'
    return f'<p class="road">{home_}: {" · ".join(bits)}</p>' if bits else ""


def make(files, order, i):
    """Write one page into files, and give back its line for the search."""
    p, key, title, group = order[i]
    x, out = TEXT[LANG], PAGES[p]
    page, text = Page(p, out), p.read_text().split("\n", 1)[1]
    ref = key.startswith("r-")
    if not ref:
        text = re.split(r"\n---\n+(?=←|\[Syllabus\])", text)[0]
    if key.isdigit():
        pic = PICTURE.get(key, key)
        at = text.find(x["picture"])
        if at < 0 and x["step_h"] in text:
            text = text.replace(x["step_h"], f"\n{x['picture']}\n\n<!-- viz:{pic} -->\n{x['step_h']}", 1)
            pic, at = None, text.find(x["picture"])
        if at < 0:
            problems.append(f"{p.name}: no '{x['picture']}' ({LANG})")
        body = page.blocks(text[:at].split("\n"))
        page.pic = pic
        body += page.blocks(text[at:].split("\n"))
        if page.pic:
            problems.append(f"{p.name}: picture was not used ({LANG})")
        for w in EXTRA.get(key, []):
            m = list(re.finditer(rf'<h2 id="{x["steps"]}', body))
            nxt = re.search(r"<h2", body[m[-1].end():]) if m else None
            if not nxt:
                problems.append(f"{p.name}: no place for {w} ({LANG})")
                continue
            cut = m[-1].end() + nxt.start()
            body = body[:cut] + f'<h2 id="try-it-here">{x["try"]}</h2>' + viz(w) + body[cut:]
    else:
        body = page.blocks(text.split("\n"))
    if not (ref and LANG == "bn"):  # reference pages exist only once, in English
        prev, nxt = order[i - 1] if i else None, order[i + 1] if i + 1 < len(order) else None
        foot = "" if ref else f'<p class="finish"><button class="done" data-key="{key}">{x["done"]}</button></p>'
        if not ref:
            foot += road_line(p, out, {q.resolve(): (q, (f"{int(k)}. " if k.isdigit() else "") + t) for q, k, t, _ in order})
        foot += f'<nav class="pager" aria-label="{x["pager"]}">' + (f'<a href="{rel(out, PAGES[prev[0]])}">← {esc(prev[2])}</a>' if prev else "<span></span>") + (f'<a class="next" href="{rel(out, PAGES[nxt[0]])}">{esc(nxt[2])} →</a>' if nxt else "") + "</nav>"
        num = x["where"].format(int(key), group) if key.isdigit() else group
        files[out] = shell(out, title, f'<article><p class="where">{esc(num)}</p><h1>{esc(title)}</h1>{body}{foot}</article>', "ref" if ref else "lesson", key)
    plain = re.sub(r"\s+", " ", re.sub(r"[#*`|>\[\]]|\([^)]*\.md[^)]*\)|```\w*|<[^>]+>|[─│┌┐└┘├┤┬┴►▼▲◄█■▏▎]|-{3,}", " ", text))
    return {"t": title, "g": group, "u": out, "h": [re.sub("<[^>]+>", "", html.unescape(h)) for _, h in page.heads], "x": plain}


def glossary():
    """Short meanings for the word help."""
    rows = re.findall(r"^\| ([^|]+?) \| ([^|]+?) \| (\d\d)", (ROOT / "reference/glossary.md").read_text(), re.M)
    if LANG == "bn":
        bn = dict(re.split(r" \| ", ln, maxsplit=1) for ln in (SRC / "words-bn.txt").read_text().splitlines() if ln)
        if odd := {w for w, _, _ in rows} ^ bn.keys():
            problems.append(f"words-bn.txt and glossary.md differ: {sorted(odd)}")
        rows = [(w, bn.get(w, m), n) for w, m, n in rows]
    links = {k: h for _, it in GROUPS for k, _, h in it}
    return [{"w": w, "m": m, "u": links.get(n, "")} for w, m, n in rows]


def home():
    b = LANG == "bn"
    here = TEXT[LANG]["dir"] + "index.html"
    lines = ""
    for name, items in GROUPS[:-1]:
        no, _, t = name.partition(": ")
        q = GUIDE_LINE[LANG] if name == TEXT[LANG]["guides"] else (QUESTIONS_BN if b else QUESTIONS).get(no, "গতি, load, bundle, দলিল আর সংযোগ, আসল মাপ সহ।" if b else "Speed, loading, bundles, documents and connections, with real measurements.")
        stops = "".join(f'<li data-key="{k}"><a href="{rel(here, h)}">{esc(x)}</a></li>' for k, x, h in items)
        lines += f'<section class="part"><h3>{esc(name if name == TEXT[LANG]["guides"] else t or no)}</h3><p>{esc(q)}</p><ol>{stops}</ol></section>'
    first, way, app, lines_ = (rel(here, GROUPS[g][1][n][2]) for g, n in ((0, 0), (11, 0), (11, 19), (10, 5)))
    if b:
        return f"""<div class="hero"><p class="ask-bn">ঢাকার ভিতরে ডেলিভারি চার্জ কত?</p>
<h1>একটা প্রশ্নের পিছু নিয়ে পুরো Kothok ঘুরে দেখুন</h1>
<p>কাস্টমার জানতে চায় ঢাকার ভেতরে ডেলিভারির খরচ কত। প্রায় এক সেকেন্ডে সে সত্যি উত্তর পায়, সাথে উৎস। মাঝখানে যা যা ঘটে, এই কোর্স তার সবটা বোঝায়: 45টা পাঠ, টুলের 19টা গাইড (শূন্য থেকে গভীর), 6টা গভীর পাতা, আর ছোট একটা Kothok, যেটা আপনি ভাঙতে আর ঠিক করতে পারেন।</p>
<p class="go"><a class="btn" id="continue" href="{first}">পাঠ 1 দিয়ে শুরু করুন</a> <a href="{way}">নতুনদের পথ</a> <a href="{app}">নিজের প্রথম backend বানান</a> <a href="{lines_}">সব সংযোগ দেখুন</a></p></div>
{viz("home")}
<h2>পথটা</h2><p class="lead">পথটা তথ্যের সাথে চলে: আগে কীভাবে বানাই, তারপর জ্ঞান ভেতরে যায়, উত্তর বের হয়, দ্রুত হয়, ঠিক বলে প্রমাণিত হয়, আর কাস্টমারের কাছে পৌঁছায়। FastAPI, database, Redis বা Docker নতুন লাগে? <a href="{way}">নতুনদের পথ</a> ধরে চলুন: সেখানে টুলের গাইডগুলো পাঠের মাঝে মাঝে, ঠিক ক্রমে বসানো।</p>
<div class="parts">{lines}</div>"""
    return f"""<div class="hero"><p class="ask-bn" lang="bn">ঢাকার ভিতরে ডেলিভারি চার্জ কত?</p>
<h1>Follow one question through the whole of Kothok</h1>
<p>A customer asks what delivery inside Dhaka costs. In about a second they get a true answer with its source. This course explains everything that happens in between: 45 lessons, 19 tool guides from zero to deep, 6 deep dives, and a small Kothok you can break and repair.</p>
<p class="go"><a class="btn" id="continue" href="{first}">Start with lesson 1</a> <a href="{way}">The beginner's road</a> <a href="{app}">Build your first backend</a> <a href="{lines_}">See every connection</a></p></div>
{viz("home")}
<h2>The route</h2><p class="lead">It follows the data: first how we build, then knowledge goes in, an answer comes out, it gets fast, it is proved right, and it reaches customers. New to FastAPI, databases, Redis or Docker? Follow <a href="{way}">the beginner's road</a>: it puts the tool guides between the lessons, in the right order.</p>
<div class="parts">{lines}</div>"""


GUIDE_LINE = {"en": "Docker, FastAPI, Pydantic, database, Redis, RAG, search, AI models, React and tests. Each one starts at zero.",
              "bn": "Docker, FastAPI, Pydantic, database, Redis, RAG, search, AI মডেল, React আর test। প্রতিটা শূন্য থেকে শুরু।"}
QUESTIONS = {"Part 0": "What are we building?", "Part 1": "How does an idea become an issue, then code?",
             "Part 2": "How does it all start with one command?", "Part 3": "How does one request travel safely?",
             "Part 4": "How does a website become approved knowledge?", "Part 5": "How does a question become a true answer?",
             "Part 6": "How do we make it fast, and prove it?", "Part 7": "How do we prove the agent is right?",
             "Part 8": "How do real people use it, and how does it stay right?", "Part 9": "How does the whole system stay safe and alive?"}
QUESTIONS_BN = {"Part 0": "আমরা কী বানাচ্ছি?", "Part 1": "ভাবনা কীভাবে issue হয়, তারপর কোড?",
                "Part 2": "এক কমান্ডে সব কীভাবে চালু হয়?", "Part 3": "একটা request নিরাপদে কীভাবে যায়?",
                "Part 4": "ওয়েবসাইট কীভাবে অনুমোদিত জ্ঞান হয়?", "Part 5": "প্রশ্ন কীভাবে সত্যি উত্তর হয়?",
                "Part 6": "কীভাবে দ্রুত করি, আর প্রমাণ করি?", "Part 7": "Agent যে ঠিক, কীভাবে প্রমাণ করি?",
                "Part 8": "আসল মানুষ কীভাবে ব্যবহার করে, আর এটা ঠিক থাকে কীভাবে?", "Part 9": "পুরো সিস্টেম কীভাবে নিরাপদ আর সচল থাকে?"}

if __name__ == "__main__":
    sys.exit(main())
