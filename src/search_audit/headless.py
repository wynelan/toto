"""Minimal headless-Chrome driver over the Chrome DevTools Protocol (stdlib only).

``google-chrome --headless --dump-dom`` hangs on some Chrome builds, so this
module launches headless Chrome with a remote-debugging port, opens the URL in
a fresh tab, waits for the page to settle and reads the rendered DOM.

It only *reads* the page a normal browser would show.  It does not solve or
bypass CAPTCHAs or bot challenges; if the engine shows one, the caller records
it as ``captcha``.
"""
from __future__ import annotations

import base64
import json
import os
import shutil
import socket
import struct
import subprocess
import tempfile
import time
import urllib.request
from urllib.parse import urlparse


def find_chrome() -> str | None:
    for c in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        p = shutil.which(c)
        if p:
            return p
    return None


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class _WS:
    """Tiny RFC 6455 client sufficient for CDP text frames."""

    def __init__(self, url: str, timeout: float = 30.0):
        u = urlparse(url)
        self.sock = socket.create_connection((u.hostname, u.port or 80), timeout=timeout)
        self.sock.settimeout(timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        path = u.path + ("?" + u.query if u.query else "")
        req = (f"GET {path} HTTP/1.1\r\nHost: {u.hostname}:{u.port}\r\nUpgrade: websocket\r\n"
               f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.sock.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("websocket handshake failed")
            buf += chunk
        if b" 101 " not in buf.split(b"\r\n", 1)[0]:
            raise ConnectionError("websocket upgrade refused")
        self._buf = buf.split(b"\r\n\r\n", 1)[1]

    def _read(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("websocket closed")
            self._buf += chunk
        out, self._buf = self._buf[:n], self._buf[n:]
        return out

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        mask = os.urandom(4)
        header = bytes([0x80 | opcode])
        n = len(payload)
        if n < 126:
            header += bytes([0x80 | n])
        elif n < 65536:
            header += bytes([0x80 | 126]) + struct.pack("!H", n)
        else:
            header += bytes([0x80 | 127]) + struct.pack("!Q", n)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(header + mask + masked)

    def send(self, text: str) -> None:
        self._send_frame(0x1, text.encode())

    def recv(self) -> str:
        parts = []
        while True:
            b1, b2 = self._read(2)
            fin, opcode = b1 & 0x80, b1 & 0x0F
            n = b2 & 0x7F
            if n == 126:
                n = struct.unpack("!H", self._read(2))[0]
            elif n == 127:
                n = struct.unpack("!Q", self._read(8))[0]
            mask = self._read(4) if b2 & 0x80 else None
            data = self._read(n)
            if mask:
                data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
            if opcode == 0x9:  # ping
                self._send_frame(0xA, data)
                continue
            if opcode == 0x8:
                raise ConnectionError("websocket closed by peer")
            if opcode in (0x0, 0x1, 0x2):
                parts.append(data)
                if fin:
                    return b"".join(parts).decode("utf-8", "replace")

    def close(self) -> None:
        try:
            self._send_frame(0x8, b"")
        except OSError:
            pass
        self.sock.close()


class HeadlessChrome:
    """Context manager that renders pages in a private headless Chrome profile."""

    def __init__(self, user_agent: str | None = None, settle_seconds: float = 5.0, startup_timeout: float = 20.0):
        self.user_agent = user_agent
        self.settle_seconds = settle_seconds
        self.startup_timeout = startup_timeout
        self.proc = None
        self.tmp = None
        self.port = None
        self._id = 0

    def __enter__(self):
        chrome = find_chrome()
        if not chrome:
            raise FileNotFoundError("no Chrome/Chromium binary found")
        self.tmp = tempfile.mkdtemp(prefix="search-audit-chrome-")
        self.port = _free_port()
        cmd = [chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage",
               "--no-first-run", "--disable-extensions", f"--user-data-dir={self.tmp}",
               f"--remote-debugging-port={self.port}"]
        if self.user_agent:
            cmd.append(f"--user-agent={self.user_agent}")
        cmd.append("about:blank")
        self.proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.monotonic() + self.startup_timeout
        while time.monotonic() < deadline:
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/version", timeout=2).read()
                return self
            except Exception:
                if self.proc.poll() is not None:
                    break
                time.sleep(0.25)
        self.__exit__(None, None, None)
        raise RuntimeError("headless Chrome did not start")

    def __exit__(self, *exc):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        if self.tmp:
            shutil.rmtree(self.tmp, ignore_errors=True)
        return False

    def _http(self, path: str, method: str = "GET"):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", method=method)
        return json.loads(urllib.request.urlopen(req, timeout=10).read() or b"null")

    def _call(self, ws: _WS, method: str, **params):
        self._id += 1
        mid = self._id
        ws.send(json.dumps({"id": mid, "method": method, "params": params}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get("id") == mid:
                return msg

    def render(self, url: str) -> tuple[str, str]:
        """Open ``url`` in a new tab; return (final_url, rendered_html)."""
        target = self._http("/json/new?about:blank", method="PUT")
        ws = _WS(target["webSocketDebuggerUrl"])
        try:
            self._call(ws, "Page.navigate", url=url)
            time.sleep(self.settle_seconds)
            html = self._call(ws, "Runtime.evaluate", expression="document.documentElement.outerHTML",
                              returnByValue=True)["result"]["result"].get("value", "")
            final = self._call(ws, "Runtime.evaluate", expression="location.href",
                               returnByValue=True)["result"]["result"].get("value", url)
            return final, html
        finally:
            ws.close()
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/close/{target['id']}", timeout=5).read()
            except Exception:
                pass


def render_url(url: str, user_agent: str | None = None, settle_seconds: float = 5.0) -> tuple[str, str]:
    with HeadlessChrome(user_agent=user_agent, settle_seconds=settle_seconds) as hc:
        return hc.render(url)
