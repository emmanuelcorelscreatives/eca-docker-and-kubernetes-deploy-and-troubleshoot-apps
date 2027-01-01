import json
import os
import signal
import socket
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

BIND_HOST = os.getenv("BIND_HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8080"))
APP_VERSION = os.getenv("APP_VERSION", "2.7.0")


def _handle_sigterm(signum, frame):
    print("[catalog-api] SIGTERM received, shutting down cleanly", flush=True)
    sys.exit(0)


signal.signal(signal.SIGTERM, _handle_sigterm)


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {
                "status": "ok",
                "service": "catalog-api",
                "version": APP_VERSION,
                "host": socket.gethostname(),
            })
        elif self.path == "/crash":
            print("[catalog-api] FATAL simulated process crash!", flush=True)
            os._exit(1)
        else:
            self._send(200, {
                "service": "catalog-api",
                "version": APP_VERSION,
                "host": socket.gethostname(),
                "items": 3,
            })

    def log_message(self, fmt, *args):
        print(f"[catalog-api {APP_VERSION}] {self.address_string()} - {fmt % args}", flush=True)


if __name__ == "__main__":
    print(f"[catalog-api] v{APP_VERSION} listening on {BIND_HOST}:{PORT} host={socket.gethostname()}", flush=True)
    HTTPServer((BIND_HOST, PORT), Handler).serve_forever()
