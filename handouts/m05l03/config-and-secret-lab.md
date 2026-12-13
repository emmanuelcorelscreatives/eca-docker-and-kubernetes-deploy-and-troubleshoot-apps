# M05L03 — Separate ordinary configuration from a credential

## Setup and inputs

Open the repo root in a text editor. Python 3 and PyYAML (see
[offline setup](../../docs/local-stack.md#before-docker-defensive-evidence)) are
needed only for the syntax check. No cluster, shell secret, or password file is
needed for this exercise. Inspect the raw [app-config.yaml](app-config.yaml),
the [Secret shape](secret-shape.md), and Catalog's
[ConfigMap](../../manifests/app-config.yaml),
[Deployment](../../manifests/app-deployment.yaml) and
[PostgreSQL manifest](../../manifests/postgres.yaml). The original download
has a prose header and plan-date footer; do not feed that document to kubectl.

```sh
python3 -B -c 'import yaml; from pathlib import Path; x=yaml.safe_load(Path("handouts/m05l03/app-config.yaml").read_text()); print(x["kind"], x["metadata"]["name"], sorted(x["data"]))'
```

Expected: `ConfigMap app-config ['APP_MODE', 'LOG_LEVEL']`. This confirms a
local parse and selected fields only, not API validation or app consumption.

## Exercise and worked solution

1. Find the two ordinary settings and say whether `data` belongs under
   `metadata` or `spec`. **Solution:** `data` is top-level; `APP_MODE` is
   `development`, `LOG_LEVEL` is `info`. No `spec`. Kubernetes would store
   these strings without interpreting them. Catalog does not use those keys.
2. Trace the narrated password input without creating a credential. **Solution:**
   standalone Bash uses an owner-only `local-secrets/` directory excluded from
   Git, a hidden prompt and a `printf` write without a trailing newline; unset
   the shell variable afterward. The narrated input mapping is
   `DATABASE_PASSWORD=local-secrets/database-password.txt`: left side is the
   Secret key, right side is the local path. On a dedicated learner cluster,
   creation would use an explicit context and namespace and yield an `Opaque`
   `app-credentials` Secret with one key. A nonempty byte count is expected
   for nonempty input. No actual key contents should appear in evidence.
   An existing Secret is a stop-and-reconcile condition, not a reason to replace
   it blindly. The example itself stays unapplied.
3. Map the same separation onto Catalog. **Solution:** `supplied-app-config`
   in `app-lab` supplies `DB_HOST=postgres`, `DB_NAME=appdb`, `DB_USER=appuser`
   and `DB_PASSWORD_FILE=/run/secrets/db/POSTGRES_PASSWORD` via `envFrom`.
   These are strings and a path, not a password. The required `postgres-auth`
   Secret is mounted read-only, exposes `POSTGRES_PASSWORD` as a file, and is
   referenced by the app and PostgreSQL; the latter uses
   `POSTGRES_PASSWORD_FILE`. The project input is `.secrets/db-password`,
   ignored by Git. The same content must match an existing lab database role;
   replacing the file alone is not password rotation.

For the later learner-only deployment, use the [Catalog dependency recipe](../m06l06/catalog-dependency-recipe.md)
and keep credentials out of screenshots, YAML dumps and version control. This
lesson's offline result proves neither the Secret exists nor authentication works.
