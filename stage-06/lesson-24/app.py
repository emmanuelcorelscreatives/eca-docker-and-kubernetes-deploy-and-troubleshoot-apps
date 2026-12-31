import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
import psycopg2

DB_HOST = os.environ.get("DB_HOST", "db")
DB_PORT = int(os.environ.get("DB_PORT", "5432"))
DB_NAME = os.environ.get("DB_NAME", "catalog")
DB_USER = os.environ.get("DB_USER", "catalog_user")
CACHE_PATH = os.environ.get("CACHE_PATH", "/tmp/catalog_cache.json")

def read_password():
    pfile = os.environ.get("DB_PASS_FILE")
    if pfile and os.path.exists(pfile):
        return open(pfile, "r", encoding="utf-8").read().strip()
    return os.environ.get("DB_PASS", "")

def get_conn():
    return psycopg2.connect(
        host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER,
        password=read_password(), connect_timeout=3
    )

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[api uid={os.getuid()}] " + (fmt % args), flush=True)

    def send_json(self, code, payload):
        body = (json.dumps(payload) + "\n").encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            try:
                conn = get_conn()
                cur = conn.cursor()
                cur.execute("SELECT 1;")
                cur.close()
                conn.close()
                self.send_json(200, {"status": "ok", "uid": os.getuid(), "gid": os.getgid(), "version": "3.0-hardened"})
            except Exception as e:
                print(f"[health error] {e}", flush=True)
                self.send_json(503, {"status": "unhealthy", "error": str(e)})
            return
        if self.path == "/cache-test":
            try:
                with open(CACHE_PATH, "w", encoding="utf-8") as f:
                    json.dump({"cached": True, "uid": os.getuid()}, f)
                self.send_json(200, {"status": "ok", "cache_path": CACHE_PATH, "writable_tmp": True, "uid": os.getuid()})
            except Exception as e:
                print(f"[cache error] {e}", flush=True)
                self.send_json(500, {"status": "error", "error": str(e)})
            return
        if self.path == "/items":
            try:
                conn = get_conn()
                cur = conn.cursor()
                cur.execute("SELECT id, name, category FROM items ORDER BY id;")
                rows = [{"id": r[0], "name": r[1], "category": r[2]} for r in cur.fetchall()]
                cur.close()
                conn.close()
                self.send_json(200, {"items": rows, "count": len(rows), "uid": os.getuid()})
            except Exception as e:
                self.send_json(500, {"error": str(e)})
            return
        self.send_json(404, {"error": "not found"})

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
