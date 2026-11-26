from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse


class ApiServer:
    def __init__(self, runner, port: int = 8080, host: str = "127.0.0.1", token: str = ""):
        self.runner = runner
        self.port = port
        self.host = host
        self.token = token
        self.httpd = None
        self.thread = None

    def snapshot(self) -> dict:
        runner = self.runner
        position = getattr(runner, "_position", None)
        pos = None
        if position:
            pos = {
                "direction": position.direction.value,
                "qty": position.qty,
                "entry_premium": position.entry_premium,
                "contract": position.contract,
            }
        return {
            "symbol": runner.symbol,
            "broker": type(runner.broker).__name__,
            "position": pos,
            "daily_pnl": round(runner.risk.state.daily_pnl, 2),
            "trades_today": runner.risk.state.trades_today,
            "halted_reason": runner.risk.state.halted_reason,
            "last_bar": runner.bars[-1].isoformat() if runner.bars else None,
            "bar_count": len(runner.bars),
        }

    class Handler(BaseHTTPRequestHandler):
        api = None

        def log_message(self, *args):
            pass

        def _send(self, code, payload):
            body = json.dumps(payload).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _authorized(self) -> bool:
            if not self.api.token:
                return True
            if self.headers.get("X-Api-Token") == self.api.token:
                return True
            qs = parse_qs(urlparse(self.path).query)
            return qs.get("token", [""])[0] == self.api.token

        def do_GET(self):
            if not self._authorized():
                self._send(401, {"error": "unauthorized"})
            elif urlparse(self.path).path == "/status":
                self._send(200, self.api.snapshot())
            else:
                self._send(404, {"error": "not found"})

        def do_POST(self):
            if not self._authorized():
                self._send(401, {"error": "unauthorized"})
            elif urlparse(self.path).path == "/stop":
                self.api.runner.stopped = True
                self._send(200, {"ok": True, "status": "stopping"})
            else:
                self._send(404, {"error": "not found"})

    def start(self) -> None:
        Handler = type("H", (self.Handler,), {"api": self})
        self.httpd = ThreadingHTTPServer((self.host, self.port), Handler)
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    def stop(self) -> None:
        if self.httpd:
            self.httpd.shutdown()
