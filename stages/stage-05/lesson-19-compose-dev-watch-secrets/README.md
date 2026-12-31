# Lesson 19: Compose for Development: Watch Mode, Bind-Mounted Code and Compose Secrets

**Stage 5: Docker Compose for Multi-Container Apps (2027)** — Emmanuel Corels Academy

## What You Build
Upgrade `catalog-stack` from Lesson 18 for secure credentials and rapid developer iteration:
- Replace plaintext password environment variables with file-mounted **Compose Secrets** at `/run/secrets/db_password` (`POSTGRES_PASSWORD_FILE` and `DB_PASS_FILE`).
- Compare classic read-only **bind-mounted dev code** (`compose.dev.yaml`) against modern **Docker Compose Watch mode** (`develop.watch` with `action: sync+restart`).
- Use `stop_grace_period: 1s` on `api` so reloads complete in ~2 seconds cleanly.

## Quick Start
```bash
cp .env.example .env
cp secrets/db_password.txt.example secrets/db_password.txt
chmod 600 secrets/db_password.txt
# Set password in secrets/db_password.txt (e.g. catalog_pass_2027)
docker compose up -d --build --wait
docker compose watch --no-up
```
