import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer

BIND_HOST = os.getenv("BIND_HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8080"))
DATA_DIR = os.getenv("DATA_DIR", "/data")

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            body = json.dumps({"status": "ok", "bind": BIND_HOST, "port": PORT}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)
        else:
            body = json.dumps({"service": "catalog-api", "version": "2.5", "items": 3}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)
    def log_message(self, fmt, *args):
        print(f"[catalog-api] {self.address_string()} - {fmt % args}", flush=True)

if __name__ == "__main__":
    if os.getenv("REQUIRE_DB_URL") == "1" and not os.getenv("DATABASE_URL"):
        raise RuntimeError("FATAL: DATABASE_URL environment variable is missing")
    print(f"Starting catalog-api on {BIND_HOST}:{PORT}", flush=True)
    HTTPServer((BIND_HOST, PORT), Handler).serve_forever()
