# Lesson 20: Milestone 2 — Run the Catalog + PostgreSQL Stack with Secrets and Healthchecks

**Stage 5: Docker Compose for Multi-Container Apps (2027) — Stage 5 Finale** — Emmanuel Corels Academy

## What You Build & Verify
Bring every Stage 5 Compose skill together end to end:
- File-mounted **Compose Secrets** (`/run/secrets/db_password`) with `POSTGRES_PASSWORD_FILE` and `DB_PASS_FILE` — zero plaintext passwords in `.env` or `docker inspect`.
- `pg_isready` (`db`) and HTTP `/health` (`api`) **healthchecks** paired with `depends_on.db.condition: service_healthy` and `--wait`.
- Private internal `db-net` (`internal: true`), labeled persistent `pg-data` volume, optional `--profile ops` `db-client`, and explicit `compose.prod.yaml` overrides (`restart: unless-stopped`, `LOG_LEVEL: warn`, `256M` memory limit).
- **Live Incident Drill:** deliberately induce a secret mismatch, observe `api` flip to `unhealthy` (HTTP `503`), diagnose `FATAL: password authentication failed` in `docker compose logs`, restore the secret, recover to `healthy`, and prove full data persistence across `docker compose down` + `up -d --wait`.

## Quick Start
```bash
cp .env.example .env
cp secrets/db_password.txt.example secrets/db_password.txt
chmod 600 secrets/db_password.txt
# Set catalog_pass_2027 in secrets/db_password.txt
docker compose -f compose.yaml -f compose.prod.yaml up -d --build --wait
docker compose -f compose.yaml -f compose.prod.yaml --profile ops up -d
docker compose -f compose.yaml --profile ops down -v
```
