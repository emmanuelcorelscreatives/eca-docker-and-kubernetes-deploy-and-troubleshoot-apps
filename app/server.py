"""Synthetic lab HTTP API: intentionally no authentication; never expose publicly."""
import json
import os
import signal
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from app.store import Store


class State:
    def __init__(self, store):
        self.store = store
        self.started = False
        self.draining = False

    def prepare(self):
        while not self.draining and not self.started:
            try:
                self.store.initialize()
                self.started = True
            except Exception:
                # Intentionally omit exceptions which can include connection details.
                print("datastore initialization unavailable; retrying", flush=True)
                time.sleep(1)


def handler(state):
    class Handler(BaseHTTPRequestHandler):
        timeout = 3

        def setup(self):
            super().setup()
            self.connection.settimeout(3)

        def log_message(self, fmt, *args):
            # Never log request bodies, identifiers, connection strings or credentials.
            pass

        def reply(self, status, body, content_type="text/plain; charset=utf-8"):
            raw = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            if self.path == "/health/live":
                return self.reply(200, "live")
            if self.path == "/health/startup":
                return self.reply(200 if state.started else 503, "started" if state.started else "starting")
            if state.draining or not state.started:
                return self.reply(503, "unavailable")
            try:
                if self.path in ("/health", "/health/ready"):
                    state.store.ready()
                    return self.reply(200, "ready")
                if self.path == "/":
                    value = state.store.get("milestone-2")
                    return self.reply(200, json.dumps({"title": "Catalog", "sample": value}), "application/json")
                if self.path.startswith("/records/"):
                    value = state.store.get(self.path.removeprefix("/records/"))
                    return self.reply(404 if value is None else 200, "not found" if value is None else value)
                return self.reply(404, "not found")
            except ValueError:
                self.reply(400, "invalid identifier")
            except Exception:
                self.reply(503, "datastore unavailable")

        def do_PUT(self):
            if state.draining or not state.started:
                return self.reply(503, "unavailable")
            if not self.path.startswith("/records/"):
                return self.reply(404, "not found")
            try:
                key = state.store.key(self.path.removeprefix("/records/"))
                lengths = self.headers.get_all("Content-Length", [])
                if self.headers.get("Transfer-Encoding") or len(lengths) != 1 or not lengths[0].isdigit():
                    return self.reply(400, "one Content-Length required")
                size = int(lengths[0])
                if not 1 <= size <= 4096:
                    return self.reply(413, "body must be 1..4096 bytes")
                if self.headers.get_content_type() != "text/plain":
                    return self.reply(415, "use text/plain")
                raw = self.rfile.read(size)
                if len(raw) != size:
                    return self.reply(400, "incomplete body")
                value = raw.decode("utf-8")
                if "\x00" in value:  # PostgreSQL text cannot contain NUL.
                    return self.reply(400, "invalid record")
                state.store.put(key, value)
                self.reply(200, "stored")
            except (ValueError, UnicodeError):
                self.reply(400, "invalid record")
            except Exception:
                self.reply(503, "datastore unavailable")
    return Handler


class Server(ThreadingHTTPServer):
    daemon_threads = False  # bounded active requests finish before process exit
    block_on_close = True


def main():
    state = State(Store())
    server = Server((os.environ.get("APP_HOST", "0.0.0.0"), int(os.environ.get("APP_PORT", "8080"))), handler(state))
    def stop(signum, frame):
        if not state.draining:
            state.draining = True
            threading.Thread(target=server.shutdown, daemon=True).start()
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    threading.Thread(target=state.prepare, daemon=True).start()
    print(f"listening on port {server.server_port}", flush=True)
    try:
        server.serve_forever(poll_interval=0.1)
    finally:
        state.draining = True
        server.server_close()


if __name__ == "__main__":
    main()
