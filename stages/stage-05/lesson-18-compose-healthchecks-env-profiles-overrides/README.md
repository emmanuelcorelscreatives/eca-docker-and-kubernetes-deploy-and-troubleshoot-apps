# Lesson 18: Compose Healthchecks, Dependencies, .env Files, Profiles and Overrides

**Stage 5: Docker Compose for Multi-Container Apps (2027)** — Emmanuel Corels Academy

## What You Build
Upgrade `catalog-stack` from Lesson 17 for production reliability:
- Externalize configuration and credentials into `.env` (with a safe `.env.example` template for Git).
- Eliminate startup race conditions using `healthcheck` (`pg_isready` on `db`, HTTP check on `api`) paired with `depends_on.db.condition: service_healthy`.
- Gate optional operations tools (`db-client`) behind `profiles: ["ops"]`.
- Layer automatic `compose.override.yaml` (dev) vs explicit `compose.prod.yaml` (production), and deploy deterministically with `docker compose up -d --wait`.

## Quick Start
```bash
cp .env.example .env
# Edit .env if needed
docker compose -f compose.yaml up -d --build --wait
docker compose -f compose.yaml --profile ops up -d
docker compose -f compose.yaml exec -T db-client psql -h db -U catalog_user -d catalog -c "SELECT * FROM items;"
docker compose -f compose.yaml -f compose.prod.yaml up -d --wait
docker compose -f compose.yaml --profile ops down -v
```
