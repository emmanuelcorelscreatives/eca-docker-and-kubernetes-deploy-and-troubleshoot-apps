"""Idempotent exercise fixtures; never resets existing records."""
import sys
from app.store import Store

FIXTURES = {"milestone-2": "Milestone 2 sample", "release-sentinel": "release-sentinel-v1"}

def main():
    store = Store()
    action = sys.argv[1] if len(sys.argv) == 2 else ""
    if action not in ("seed", "verify-seed"):
        raise SystemExit("use seed or verify-seed")
    if action == "seed":
        store.initialize()
        for key, value in FIXTURES.items():
            # Preserve unexpected prior data rather than silently overwrite it.
            store.seed_if_missing(key, value)
    for key, value in FIXTURES.items():
        if store.get(key) != value:
            raise SystemExit("fixture verification failed")
    print("seed verified: Milestone 2 sample; release-sentinel-v1")

if __name__ == "__main__":
    main()
