#!/usr/bin/env python3
"""Build the learning website and open it: python3 learn.py"""

import functools
import http.server
import subprocess
import sys
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
PORT = 8200


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


if subprocess.run([sys.executable, HERE / "site-src/build.py"]).returncode:
    sys.exit("The website has a problem. See the lines with PROBLEM above.")
if "--build" in sys.argv:
    sys.exit()
address = f"http://localhost:{PORT}"
try:
    # Only this laptop can open it
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Quiet, directory=HERE / "site"))
except OSError:
    sys.exit(f"Port {PORT} is busy. Maybe the website is already open: {address}")
print(f"Learning website: {address}   (stop with Ctrl+C)")
if "--no-browser" not in sys.argv:
    webbrowser.open(address)
try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\nStopped.")
