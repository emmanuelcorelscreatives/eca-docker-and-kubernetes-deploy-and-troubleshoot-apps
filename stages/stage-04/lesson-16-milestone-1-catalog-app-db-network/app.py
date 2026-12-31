#!/usr/bin/env python3
import json, os, subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer

DB_HOST = os.environ.get("DB_HOST", "catalog-db")
DB_NAME = os.environ.get("DB_NAME", "catalog")
DB_USER = os.environ.get("DB_USER", "catalog_user")
DB_PASS = os.environ.get("DB_PASS", "catalog_pass_2027")
PORT = int(os.environ.get("PORT", "8080"))

def run_sql(sql: str):
    env = dict(os.environ, PGPASSWORD=DB_PASS, PGCONNECT_TIMEOUT="2")
    p = subprocess.run(
        ["psql", "-h", DB_HOST, "-U", DB_USER, "-d", DB_NAME, "-At", "-F", "|", "-c", sql],
        capture_output=True, text=True, env=env, timeout=4
    )
    return p.returncode, p.stdout.strip(), p.stderr.strip()

class Handler(BaseHTTPRequestHandler):
    def send_json(self, code: int, payload: dict):
        body = (json.dumps(payload) + "\n").encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            rc, out, err = run_sql("SELECT 1;")
            if rc == 0:
                self.send_json(200, {"status": "ok", "db_host": DB_HOST, "db": "connected"})
            else:
                print(f"[ERROR] DB health check failed for host={DB_HOST}: {err}", flush=True)
                self.send_json(503, {"status": "error", "db_host": DB_HOST, "detail": err.splitlines()[0] if err else "unreachable"})
        elif self.path == "/items":
            rc, out, err = run_sql("SELECT id, name, category FROM items ORDER BY id;")
            if rc != 0:
                print(f"[ERROR] Query failed: {err}", flush=True)
                self.send_json(503, {"error": err.splitlines()[0] if err else "query failed"})
                return
            rows = []
            for line in out.splitlines():
                if "|" in line:
                    i, n, c = line.split("|", 2)
                    rows.append({"id": int(i), "name": n, "category": c})
            self.send_json(200, {"count": len(rows), "items": rows})
        else:
            self.send_json(404, {"error": "not found"})

    def do_POST(self):
        if self.path == "/items":
            n = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(n) or b"{}")
            name = data.get("name", "Unnamed").replace("'", "''")
            cat = data.get("category", "general").replace("'", "''")
            rc, out, err = run_sql(f"INSERT INTO items (name, category) VALUES ('{name}', '{cat}') RETURNING id;")
            if rc == 0:
                self.send_json(201, {"created_id": int(out.splitlines()[0]), "name": name, "category": cat})
            else:
                self.send_json(500, {"error": err})
        else:
            self.send_json(404, {"error": "not found"})

if __name__ == "__main__":
    print(f"Catalog API listening on 0.0.0.0:{PORT} -> db={DB_HOST}/{DB_NAME}", flush=True)
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
