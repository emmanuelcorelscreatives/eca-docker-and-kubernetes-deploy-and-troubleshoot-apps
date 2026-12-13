# M04L06 — Catalog stack recipe (replacement handout)

Use the repository's integrated Catalog, not Flaskr, the Node sample, the
standalone readiness client, or an unrelated pre-existing Compose stack. This
handout supersedes the original M04L06 reset-first recipe for this project;
it does not claim the recorded demonstration used these exact files.
Read [setup and application contract](../../docs/local-stack.md) first.
All runtime steps below are for a disposable learner machine, **not Studio**.
POSIX shell, Python 3, Docker and Compose v2 supporting `--wait` are required.

## 1. Choose a fresh project without resetting anything

Run from this repository root. Do not reuse a populated project name merely to
make it appear empty. Existing credentials and data are evidence, not disposable
setup failures. Stop if ownership or the prior source is unclear.

```sh
set -eu
export COMPOSE_PROJECT_NAME=course-catalog-student
export HOST_PORT=18080
git status --short
git rev-parse HEAD
docker compose ls --all
docker compose ps --all
docker volume ls --filter "label=com.docker.compose.project=$COMPOSE_PROJECT_NAME"
```

For a first run, inspect these results: no resources should belong to the chosen
project. Absence from `compose ls` alone does not establish absence of old
volumes. If the project already has data, use the continuation path below or
choose a genuinely unused name and a separate lab checkout. Do not delete old
resources. Confirm the chosen loopback port is available on the learner machine.

From the project root, prepare the synthetic credential only if missing:

```sh
mkdir -m 700 -p .secrets evidence
chmod 700 .secrets evidence
if [ ! -e .secrets/db-password ]; then
  (umask 077; set -C; python3 -c 'import secrets; print(secrets.token_urlsafe(32))' > .secrets/db-password)
fi
test -s .secrets/db-password
chmod 444 .secrets/db-password
```

The private parent directory is owner-only; read-only file mode lets app UID
10001 read the file-backed Compose secret. Do not print the file, commit it, or
put it in evidence. On a reused volume this file must still match the existing
PostgreSQL role password; regenerating it is not a credential rotation procedure.

## 2. Validate, start and establish the before evidence

```sh
docker compose config --quiet
docker compose config --services
docker compose config --networks
docker compose config --volumes
docker compose up --build --wait --wait-timeout 120
docker compose ps
docker compose ps -q app > evidence/m04l06-app-before.ids
docker compose ps -q postgres > evidence/m04l06-postgres-before.ids
curl -fsS --max-time 5 -o evidence/m04l06-health-before.txt -w '%{http_code}' "http://127.0.0.1:$HOST_PORT/health" > evidence/m04l06-health-before.code
test "$(cat evidence/m04l06-health-before.code)" = 200
test "$(cat evidence/m04l06-health-before.txt)" = ready
```

Expected model: services `app`, `postgres`; network key `default`; volume key
`pgdata`. Runtime resources normally include the chosen project prefix; the
project name in `compose.yaml` is overridden by `COMPOSE_PROJECT_NAME`. App is
loopback published at 18080 → 8080; Postgres has **no** published host port. Both
services should be healthy. A quiet config check succeeds with exit 0. It does
not establish credentials, free ports or runtime health.

For the first initialization only, then record the existing fixture:

```sh
docker compose exec -T app ./bin/seed > evidence/m04l06-seed.txt
docker compose exec -T app ./bin/verify-seed > evidence/m04l06-persistence-before.txt
curl -fsS --max-time 5 "http://127.0.0.1:$HOST_PORT/" > evidence/m04l06-catalog-before.json
curl -fsS --max-time 5 "http://127.0.0.1:$HOST_PORT/records/release-sentinel" > evidence/m04l06-sentinel-before.txt
python3 -c 'import json; x=json.load(open("evidence/m04l06-catalog-before.json")); assert x == {"title":"Catalog", "sample":"Milestone 2 sample"}'
test "$(cat evidence/m04l06-sentinel-before.txt)" = release-sentinel-v1
```

Expected seed/verification line: `seed verified: Milestone 2 sample;
release-sentinel-v1` (one line). GET `/` returns JSON, not an HTML list. No
assumption that a database was empty is needed: seed inserts missing fixture
keys but never overwrites a conflicting value, and verification must pass.
A conflict is a failed check to investigate, not an instruction to reset.

## 3. Replace only app containers; preserve the datastore

This bounded variant of the original all-container replacement keeps the
Postgres container and volume intact. It proves **app replacement readback**,
not database-container replacement, volume recovery or a successful restore.
In this dedicated learner project only:

```sh
docker compose up --no-deps --force-recreate --wait --wait-timeout 120 app
docker compose ps -q app > evidence/m04l06-app-after.ids
docker compose ps -q postgres > evidence/m04l06-postgres-after.ids
test -s evidence/m04l06-app-before.ids
test -s evidence/m04l06-app-after.ids
if cmp -s evidence/m04l06-app-before.ids evidence/m04l06-app-after.ids; then
  printf '%s\n' 'FAIL: no app replacement established' >&2
  exit 1
fi
test -s evidence/m04l06-postgres-before.ids
cmp evidence/m04l06-postgres-before.ids evidence/m04l06-postgres-after.ids
curl -fsS --max-time 5 -o evidence/m04l06-health-after.txt -w '%{http_code}' "http://127.0.0.1:$HOST_PORT/health" > evidence/m04l06-health-after.code
test "$(cat evidence/m04l06-health-after.code)" = 200
test "$(cat evidence/m04l06-health-after.txt)" = ready
docker compose exec -T app ./bin/verify-seed > evidence/m04l06-persistence-after.txt
curl -fsS --max-time 5 "http://127.0.0.1:$HOST_PORT/" > evidence/m04l06-catalog-after.json
curl -fsS --max-time 5 "http://127.0.0.1:$HOST_PORT/records/release-sentinel" > evidence/m04l06-sentinel-after.txt
cmp evidence/m04l06-persistence-before.txt evidence/m04l06-persistence-after.txt
cmp evidence/m04l06-catalog-before.json evidence/m04l06-catalog-after.json
cmp evidence/m04l06-sentinel-before.txt evidence/m04l06-sentinel-after.txt
```

Do not seed again between the before and after reads. All comparisons must
succeed. A missing record, unchanged app ID, changed database ID, or unhealthy
app leaves this acceptance incomplete. Stop and record the failed step. These
checks are for synthetic fixtures only; keep evidence private until redacted.

## 4. Continue safely in a new terminal

Re-enter repository root and restore the same `COMPOSE_PROJECT_NAME` and
`HOST_PORT`. Reuse the existing credential file. Validate config, run
`docker compose up --build --wait --wait-timeout 120`, check `docker compose ps`,
request `/health` on the configured loopback port and run `./bin/verify-seed`
inside `app`. **Do not seed or recreate credentials** as a routine health check.
For a data-preserving stop use `docker compose stop`. It is a stop, not evidence
of container replacement. No reset or volume-removal command is part of this
recipe or required for passing it.

If anything fails, capture focused `docker compose ps --all` and
`docker compose logs --tail 50 app postgres` output, redact it, and record the
failure before any correction. Healthy `pg_isready` alone does not prove that
the app password or schema is usable. Return to the smallest failed dependency.

**Exercise:** The after sentinel is missing, but health is ready. Is reseeding a
valid way to complete the comparison? **Solution:** No. Health establishes the
readiness query, not the original record. Preserve the failure, check the
project identity, configured database and volume, and compare to before evidence.
