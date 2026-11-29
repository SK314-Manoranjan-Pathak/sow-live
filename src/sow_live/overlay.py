"""Native overlay: a local HTTP server feeding the sow-overlay window.

The server listens on 127.0.0.1 only, on a random port, and every path is
prefixed with a random token so other local processes or web pages can't
read the call state or send commands.
"""

from __future__ import annotations

import json
import secrets
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .config import BIN_DIR, framework_file

OVERLAY_BIN = BIN_DIR / "sow-overlay"


def build(quiet: bool = True) -> bool:
    """Compile the overlay app if missing or outdated."""
    import hashlib

    src = framework_file("live", "overlay.swift")
    stamp = BIN_DIR / ".overlay.sha"
    digest = hashlib.sha256(src.read_bytes()).hexdigest()
    if OVERLAY_BIN.exists() and stamp.exists() and stamp.read_text() == digest:
        return True
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["swiftc", "-O", "-o", str(OVERLAY_BIN), str(src)], capture_output=True, text=True)
    if r.returncode != 0:
        if not quiet:
            print(r.stderr[-1500:])
        return False
    stamp.write_text(digest)
    return True


class Overlay:
    def __init__(self, panel):
        self.panel = panel
        self.token = secrets.token_urlsafe(16)
        self.html = framework_file("live", "overlay.html").read_bytes()
        self.server: ThreadingHTTPServer | None = None
        self.proc: subprocess.Popen | None = None

    def _handler(self):
        ov = self
        prefix = f"/{self.token}"

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):  # keep the terminal clean
                pass

            def _send(self, code: int, body: bytes, ctype: str) -> None:
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path in (prefix, prefix + "/"):
                    return self._send(200, ov.html, "text/html; charset=utf-8")
                if self.path == prefix + "/state":
                    try:
                        data = json.dumps(ov.panel.snapshot(), ensure_ascii=False).encode()
                    except Exception as e:  # never kill the server on a render error
                        data = json.dumps({"error": str(e)}).encode()
                    return self._send(200, data, "application/json")
                self._send(404, b"not found", "text/plain")

            def do_POST(self):
                if self.path != prefix + "/cmd":
                    return self._send(404, b"not found", "text/plain")
                n = min(int(self.headers.get("Content-Length", 0)), 4000)
                line = self.rfile.read(n).decode("utf-8", "ignore").strip()
                ov.panel.handle(line)
                self._send(200, json.dumps({"message": ov.panel.message}).encode(), "application/json")

        return H

    def start(self) -> bool:
        if not build():
            self.panel.message = "Overlay could not be built (swiftc failed); using the terminal panel only."
            return False
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        threading.Thread(target=self.server.serve_forever, daemon=True, name="overlay-http").start()
        port = self.server.server_address[1]
        # The page uses relative URLs, so serve it under the token prefix.
        url = f"http://127.0.0.1:{port}/{self.token}/"
        self.html = self.html.replace(b'fetch("/cmd"', b'fetch("cmd"').replace(b'fetch("/state")', b'fetch("state")')
        self.url = url
        self.stopping = False
        self._launch()
        threading.Thread(target=self._watch, daemon=True, name="overlay-watch").start()
        return True

    def _launch(self) -> None:
        self.proc = subprocess.Popen([str(OVERLAY_BIN), self.url], stdout=subprocess.DEVNULL,
                                     stderr=open(BIN_DIR / "overlay.log", "a"))

    def _watch(self) -> None:
        """If the window app exits during the call, bring it back (at most 5 times)."""
        import time

        restarts = 0
        while not self.stopping:
            time.sleep(2)
            if self.stopping or self.proc is None or self.proc.poll() is None:
                continue
            if restarts >= 5:
                self.panel.message = "Overlay keeps closing; type `o` to reopen it, or use the terminal."
                return
            restarts += 1
            self._launch()

    def reopen(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()  # the watcher relaunches it, which also brings it to the front
        elif self.server:
            self._launch()

    def stop(self) -> None:
        self.stopping = True
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
        if self.server:
            self.server.shutdown()
