# Lesson 13: Docker Networks and Container DNS — Bridge, Host, None and User-Defined Networks (2027)

**Stage 4 Opener:** Docker Networking and Storage (2027)  
**Instructor:** Emmanuel Corels · **Academy:** [Emmanuel Corels Academy](https://www.emmanuelcorels.com)

## What You Build & Prove in This Lesson
1. Prove why container-name DNS fails on Docker's default `bridge` network (inherits host `/etc/resolv.conf`), while raw IP connectivity succeeds.
2. Create a user-defined bridge network (`catalog-net`, `172.28.0.0/24`) and verify Docker's embedded DNS server at `127.0.0.11` for container names and `--network-alias` names.
3. Isolate a database tier on an `--internal` bridge network (`db-net`, `172.29.0.0/24`) and bridge tiers dynamically with `docker network connect` / `disconnect`.
4. Compare the built-in `none` (air-gapped loopback-only) and `host` (shared Linux host stack, zero NAT) drivers.
5. Reproduce and fix the classic `127.0.0.1` vs `0.0.0.0` loopback bind mistake, then clean up unused networks with `docker network prune -f`.

## Files in This Folder
- `Dockerfile.api`, `default.conf`, `loopback.conf` — minimal Nginx-based `catalog-api:v1` JSON health responder and loopback bug config
- `Dockerfile.db`, `db.conf` — minimal `catalog-db:v1` status responder on port 5432
- `Lesson_13_Cheat_Sheet.pdf` — 1-page printable quick reference

See [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md#lesson-13-docker-networks-and-container-dns-bridge-host-none-and-user-defined-networks) for every command with line-by-line explanations.
