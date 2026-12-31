# Lesson 16: Milestone 1 — Containerize the Catalog App with a DB Volume and Private Network (2027)

**Stage 4 Finale:** Docker Networking and Storage (2027)  
**Instructor:** Emmanuel Corels · **Academy:** [Emmanuel Corels Academy](https://www.emmanuelcorels.com)

## What You Build & Prove in Milestone 1
1. Build a hardened multi-stage non-root `catalog-api:1.0` image (`57MB`, `UID 1000:1000`).
2. Segment traffic across two user-defined bridge networks: `catalog-edge-net` and `catalog-db-net --internal` (zero external internet egress for PostgreSQL 16).
3. Persist real PostgreSQL 16 rows in a labeled named volume (`catalog-pg-data`), destroy `catalog-db` with `docker rm -f`, recreate it, and prove zero data loss.
4. Perform a clean read-only volume backup (`catalog-pg-backup.tar.gz`) and restore verification into `catalog-pg-restored` preserving numeric `UID 70:70` and `PG_VERSION=16`.
5. Run a live 3-step troubleshooting pass turning a `503 Service Unavailable` outage into `200 OK` by diagnosing `docker logs`, checking `docker inspect` networks, and connecting `catalog-db-net`.

## Files in This Folder
- `Dockerfile` — multi-stage non-root Python 3.12 + PostgreSQL client runtime
- `app.py` — Catalog HTTP API (`GET /health`, `GET /items`, `POST /items`)
- `init.sql` — initial PostgreSQL schema and seed records
- `Lesson_16_Cheat_Sheet.pdf` — 1-page printable quick reference

See [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md#lesson-16-milestone-1--containerize-the-catalog-app-with-a-db-volume-and-private-network) for every command and the **Stage 4 Challenge** leading into Stage 5 (Docker Compose).
