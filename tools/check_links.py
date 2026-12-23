"""Check that every local link in the Markdown files points to a real file: python3 tools/check_links.py"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
bad = total = 0
for page in sorted(ROOT.rglob("*.md")):
    if {"playground", "node_modules"} & set(page.parts):
        continue
    # Examples inside code blocks are not links
    text = re.sub(r"```.*?```", "", page.read_text(), flags=re.S)
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        if re.match(r"(https?:|#|mailto:)", target):
            continue
        total += 1
        if not (page.parent / target.split("#")[0]).exists():
            bad += 1
            print(f"{page.relative_to(ROOT)}: {target}")
print(f"{total} links checked, {bad} broken")
sys.exit(1 if bad else 0)
