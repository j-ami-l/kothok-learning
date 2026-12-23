#!/usr/bin/env python3
"""The learning website.

python3 learn.py            build it (only when something changed) and open it on this laptop
python3 learn.py --publish  put the newest version on the internet (GitHub Pages)
"""

import functools
import hashlib
import http.server
import os
import re
import shutil
import subprocess
import sys
import tempfile
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEB, SITE = HERE / "web", HERE / "web/out"
STAMP = WEB / ".next/built-from"
PORT = 8200
PUBLIC = ("j-ami-l", "learn-kothok")  # GitHub account and repository of the public website
SKIP = {"node_modules", ".local-out", ".next", "out", ".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache"}


def fingerprint():
    """Changes when any file changes that the website shows."""
    h = hashlib.sha256()
    for base in (HERE, HERE.parent / "kothok"):
        for folder, folders, files in os.walk(base):
            folders[:] = sorted(f for f in folders if f not in SKIP)
            for name in sorted(files):
                if name in ("next-env.d.ts", "tsconfig.tsbuildinfo"):
                    continue
                s = (Path(folder) / name).lstat()
                h.update(f"{folder}/{name} {s.st_mtime_ns} {s.st_size}\n".encode())
    return h.hexdigest()


def build():
    if not (HERE.parent / "kothok/backend").exists():
        sys.exit("The website shows files of the real Kothok. Put it next to this folder first:\n  git clone https://github.com/DeadlineDodgers/Kothok.git ../kothok\nOr read online: https://j-ami-l.github.io/learn-kothok/")
    if not shutil.which("pnpm"):
        sys.exit("The website needs Node.js 22+ and pnpm. Kothok's frontend uses the same two tools.")
    if not (WEB / "node_modules").exists():
        print("First time: installing the libraries of the website...")
        if subprocess.run("pnpm install --frozen-lockfile", shell=True, cwd=WEB).returncode:
            sys.exit("The libraries could not be installed. Is there an internet connection?")
    now = fingerprint()
    if (SITE / "index.html").exists() and STAMP.exists() and STAMP.read_text() == now:
        return print("Nothing changed: the website is up to date.")
    print("Checking the lessons and building the website (about 25 seconds)...")
    done = subprocess.run("pnpm --silent build", shell=True, cwd=WEB, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if done.returncode:
        print(done.stdout[-5000:])
        sys.exit("The website has a problem. The lines above say where.")
    STAMP.write_text(now)


README = """# Learn Kothok

The built pages of the Kothok course, in English and Bangla: https://{0}.github.io/{1}/

This repository is made by a program (`learn.py --publish`). Do not change files here: the next version replaces them.
"""


def publish():
    """Build for the public address and send only the finished pages, never the working folder."""
    owner, repo = PUBLIC
    run = functools.partial(subprocess.run, check=True)
    build()  # all checks, and a good local version to come back to
    stamp, local = STAMP.read_text(), WEB / ".local-out"
    SITE.rename(local)
    with tempfile.TemporaryDirectory() as temp:
        pages = Path(temp) / "pages"
        try:
            print("Building for the public address...")
            env = {**os.environ, "SITE_URL": f"https://{owner}.github.io", "SITE_BASE_PATH": f"/{repo}"}
            run("pnpm --silent exec next build", shell=True, cwd=WEB, env=env, stdout=subprocess.DEVNULL)
            shutil.move(SITE, pages)
        finally:
            shutil.rmtree(SITE, ignore_errors=True)
            local.rename(SITE)
            STAMP.write_text(stamp)
        private = [str(Path.home()).encode(), str(HERE.parent).encode()]
        for f in pages.rglob("*"):
            if f.is_file() and any(p in f.read_bytes() for p in private):
                sys.exit(f"Not published: {f.relative_to(pages)} contains a folder path of this computer.")
        (pages / ".nojekyll").touch()  # without it GitHub hides the folder _next
        (pages / "README.md").write_text(README.format(owner, repo))
        user = subprocess.run(["gh", "api", f"users/{owner}", "-q", ".id"], capture_output=True, text=True, check=True).stdout.strip()
        git = ["git", "-c", f"user.name={owner}", "-c", f"user.email={user}+{owner}@users.noreply.github.com"]
        run([*git, "init", "-q", "-b", "main"], cwd=pages)
        run([*git, "add", "-A"], cwd=pages)
        run([*git, "commit", "-q", "-m", "Publish the website"], cwd=pages)
        # This repository holds only made pages, so every version replaces the last one
        run([*git, "push", "-q", "--force", f"https://github.com/{owner}/{repo}.git", "main"], cwd=pages)
    print(f"Sent. In one or two minutes it is here: https://{owner}.github.io/{repo}/")


def new_address(path):
    """Pages of the first website had other addresses. Old bookmarks still work."""
    m = re.fullmatch(r"/(bn/)?(lessons|guides|deep|reference|code)/(.+)\.html", path)
    if m:
        lang, kind = "bn" if m[1] else "en", {"deep": "deep-dives", "code": "files"}.get(m[2], m[2])
        return f"/{lang}/files/" if kind == "files" else f"/{lang}/{kind}/{m[3].lower()}/"
    return {"/bn/index.html": "/bn/", "/bn": "/bn/"}.get(path)


class Pages(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        goal = new_address(self.path.split("?")[0].split("#")[0])
        if goal and not Path(self.translate_path(self.path)).is_file():
            self.send_response(301)
            self.send_header("Location", goal)
            self.send_header("Content-Length", "0")
            return self.end_headers()
        super().do_GET()

    def send_error(self, code, message=None, explain=None):
        page = SITE / "404.html"
        if code != 404 or not page.exists():
            return super().send_error(code, message, explain)
        body = page.read_bytes()
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def end_headers(self):
        # Files in _next/static have a new name after every change, so the browser may keep them
        keep = self.path.startswith("/_next/static/")
        self.send_header("Cache-Control", "public, max-age=31536000, immutable" if keep else "no-cache")
        super().end_headers()


if __name__ == "__main__":
    if "--publish" in sys.argv:
        sys.exit(publish())
    build()
    if "--build" in sys.argv:
        sys.exit()
    address = f"http://localhost:{PORT}"
    try:
        # Only this laptop can open it
        server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Pages, directory=SITE))
    except OSError:
        sys.exit(f"Port {PORT} is busy. Maybe the website is already open: {address}")
    print(f"Learning website: {address}   (stop with Ctrl+C)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
