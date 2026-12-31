import json
import os
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
import psycopg

BIND_HOST = os.getenv("BIND_HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8080"))
DATABASE_URL = os.getenv("DATABASE_URL", "")


def init_db():
    for attempt in range(1, 16):
        try:
            with psycopg.connect(DATABASE_URL, connect_timeout=3) as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        CREATE TABLE IF NOT EXISTS catalog_items (
                            id SERIAL PRIMARY KEY,
                            sku TEXT UNIQUE NOT NULL,
                            name TEXT NOT NULL,
                            price_cents INT NOT NULL
                        )
                        """
                    )
                    cur.execute(
                        """
                        INSERT INTO catalog_items (sku, name, price_cents) VALUES
                          ('CAT-001', 'Hardened Container Base', 4900),
                          ('CAT-002', 'Signed SBOM Bundle', 2900),
                          ('CAT-003', 'Digest-Pinned Release Kit', 7900)
                        ON CONFLICT (sku) DO NOTHING
                        """
                    )
                conn.commit()
            print("[catalog-api] PostgreSQL schema ready", flush=True)
            return
        except Exception as exc:
            print(f"[catalog-api] waiting for DB (attempt {attempt}/15): {exc}", flush=True)
            time.sleep(1)
    raise RuntimeError("Could not connect to PostgreSQL after 15 attempts")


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
            try:
                with psycopg.connect(DATABASE_URL, connect_timeout=2) as conn:
                    with conn.cursor() as cur:
                        cur.execute("SELECT COUNT(*) FROM catalog_items")
                        count = cur.fetchone()[0]
                self._send(200, {
                    "status": "ok",
                    "service": "catalog-api",
                    "version": "2.6.0",
                    "db": "connected",
                    "items": count,
                    "uid": os.getuid(),
                })
            except Exception as exc:
                self._send(503, {"status": "degraded", "error": str(exc)})
        elif self.path == "/items":
            with psycopg.connect(DATABASE_URL, connect_timeout=2) as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT id, sku, name, price_cents FROM catalog_items ORDER BY id")
                    rows = [
                        {"id": r[0], "sku": r[1], "name": r[2], "price_cents": r[3]}
                        for r in cur.fetchall()
                    ]
            self._send(200, {"service": "catalog-api", "items": rows})
        else:
            self._send(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        print(f"[catalog-api] {self.address_string()} - {fmt % args}", flush=True)


if __name__ == "__main__":
    if not DATABASE_URL:
        raise RuntimeError("FATAL: DATABASE_URL is required")
    init_db()
    print(f"[catalog-api] listening on {BIND_HOST}:{PORT} as uid={os.getuid()}", flush=True)
    HTTPServer((BIND_HOST, PORT), Handler).serve_forever()
