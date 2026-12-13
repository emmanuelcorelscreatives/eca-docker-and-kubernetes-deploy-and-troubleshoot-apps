# Supplied application: Catalog

This repository provides a synthetic Catalog service for the main course project.
It is not a public service: the exercise API has no authentication or TLS. Use
only a disposable learner environment, loopback access and invented data. The
PostgreSQL bootstrap role is shared with the app for this lab only; production
would need separate schema-owner and least-privilege runtime roles. Do not mix
standalone teaching fixtures with the project manifests.

## Map the application (M01)

`curl` or a browser → loopback published port → Python handler (`app/server.py`,
container port 8080) → `app/store.py` → PostgreSQL Service (`postgres:5432`) →
`appdb.records` on a named Compose volume or `postgres-data` PVC. `GET /` is
JSON with title `Catalog` and the current `milestone-2` sample (null until seeded).
`PUT /records/<id>` accepts 1–4096 bytes of UTF-8 `text/plain` (no NUL); `GET` on the same
path returns the exact stored text, or 404 for a missing ID. An identifier uses
1–64 ASCII letters, digits, `_` or `-`. The Dockerfile installs the pinned Python
driver and runs UID/GID 10001; its base-image tag is educational, not immutable.

## Before Docker (defensive evidence)

Python 3.12+; install `requirements-checks.txt` in an isolated environment if
PyYAML is not already available. From the repo root:

```sh
python -B -m unittest discover -s tests -v
```

Expected: all tests pass. Tests drive real HTTP handler bytes in memory, use a
private temporary SQLite file, and inspect YAML relationships. No listening
socket, daemon, database service, or credentials are needed. SQLite is not proof
of PostgreSQL behavior; the offline YAML checks are not an API-server validation.

## Milestones 1–3: Docker, Compose and separation

For the complete current setup, first-time credential handling, app replacement
and evidence procedure, follow the [M04L06 Catalog stack recipe](../handouts/m04l06/catalog-stack-recipe.md)
and [acceptance record](../handouts/m04l06/catalog-acceptance.md). These replace
the original reset-first handouts for this integrated project. Use the same
project name and selected port whenever continuing an existing lab. Do not
reset or replace old credentials to make a check pass. The recipe names services
`app` and `postgres`, network `default`, and named volume `pgdata`.

Expected: `app` and `postgres` healthy; `/health` returns `ready`; the seed
command prints both fixture names; `/` returns JSON with `Milestone 2 sample`.
For a user-path check:

```sh
curl -fsS -X PUT -H 'Content-Type: text/plain' --data-binary 'offline lab sample' "http://127.0.0.1:$HOST_PORT/records/student-check"
curl -fsS "http://127.0.0.1:$HOST_PORT/records/student-check"
```

For persistence, record the previous curl output, stop only this lab stack with
`docker compose stop`, then `docker compose up --wait --wait-timeout 120` and
repeat `./bin/verify-seed` and the last GET. Expect the same bytes without reseeding.
This is restart evidence, not container replacement or backup proof. To evaluate
app replacement without touching the database, on the dedicated lab only use
`docker compose up --no-deps --force-recreate --wait --wait-timeout 120 app`, then
repeat the reads. Do not remove the database volume. Failure: inspect `docker
compose ps --all` and `docker compose logs --tail 50 app postgres`; redact before
sharing. `pg_isready` indicates server availability, not application credential
validity. An unhealthy app with healthy Postgres merits checking credential and
schema configuration before touching the volume.
