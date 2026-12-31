# Lesson 17: Docker Compose from Scratch — Services, Networks and Volumes in compose.yaml (2027)

**Stage 5 Opener:** Docker Compose for Multi-Container Apps (2027)  
**Instructor:** Emmanuel Corels · **Academy:** [Emmanuel Corels Academy](https://www.emmanuelcorels.com)

## What You Build & Prove in This Lesson
1. Replace over a dozen manual Milestone 1 `docker` commands with one modern `compose.yaml` (Compose Specification, no obsolete `version:` key) on Docker Compose `v5.8.1` and Docker Engine `29.10.2`.
2. Validate services, networks (including `internal: true`), and labeled named volumes with `docker compose config`.
3. Launch the entire Catalog API + PostgreSQL 16 stack in one command (`docker compose up -d --build`).
4. Verify automatic service-name DNS (`db`), live API queries, and service-prefixed logs (`docker compose logs`).
5. Prove why plain `docker compose down` preserves named database volumes across recreation while `docker compose down -v` performs a full clean teardown.

## Files in This Folder
- `compose.yaml` — declarative Catalog API + PostgreSQL 16 stack with `edge-net`, `db-net` (`internal: true`), and labeled `pg-data` volume
- `Dockerfile`, `app.py`, `init.sql` — Milestone 1 Catalog App source
- `Lesson_17_Cheat_Sheet.pdf` — 1-page printable quick reference

See [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md#lesson-17-docker-compose-from-scratch-services-networks-and-volumes-in-composeyaml) for every command with line-by-line explanations.
