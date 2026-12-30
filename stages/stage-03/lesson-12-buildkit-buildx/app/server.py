import os, signal, sys
from flask import Flask, jsonify

app = Flask(__name__)

ITEMS = [
    {"id": 1, "name": "BuildKit Layer Cache", "price": 29},
    {"id": 2, "name": "Multi-Stage Slim Image", "price": 49},
]

@app.get("/health")
def health():
    return jsonify({"status": "ok", "stage": "runtime", "uid": os.getuid()})

@app.get("/items")
def items():
    return jsonify({"count": len(ITEMS), "items": ITEMS})

def handle_sigterm(signum, frame):
    print("Received SIGTERM — shutting down Catalog App cleanly", flush=True)
    sys.exit(0)

signal.signal(signal.SIGTERM, handle_sigterm)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(f"Catalog App listening on :{port} as uid={os.getuid()}", flush=True)
    app.run(host="0.0.0.0", port=port)
