# M05L04 — Configuration delivery decision sheet

Read the [worksheet](mount-vs-env-worksheet.md), Catalog's
[ConfigMap](../../manifests/app-config.yaml),
[app Deployment](../../manifests/app-deployment.yaml),
[PostgreSQL manifest](../../manifests/postgres.yaml), and
[`Store.connection`](../../app/store.py). No credentials or workload are inputs.

Exercise: For each row write the source/key, channel, when the code reads it,
what makes a change effective, and an exposure control. Then compare:

| Setting | Worked source and channel | Read timing and change response | Exposure / evidence |
| --- | --- | --- | --- |
| `DB_HOST`, `DB_NAME`, `DB_USER` | `supplied-app-config` through `envFrom` | App reads process env on each new connection; the injected values are still snapshots. A ConfigMap change needs new containers to inject new values. | These are non-secret connection settings; keep credentials out of this ConfigMap. |
| `DB_PASSWORD_FILE` | Same ConfigMap, env contains the path `/run/secrets/db/POSTGRES_PASSWORD`, not its contents | App obtains the path on each new connection, but changing the injected path needs new containers. | Check reference and path, not password bytes. |
| `POSTGRES_PASSWORD` | `postgres-auth`, read-only directory `/run/secrets/db` (no `subPath`) | App reopens the file and reads it on each new PostgreSQL connection. Refreshed bytes can be used for a later connection; the file change cannot alter an existing connection or change the server-side role password. | App uses runtime UID/GID 10001, `fsGroup: 10001`, Secret mode `0440`. Verify intended access without dumping values. |
| Server bootstrap input | `POSTGRES_PASSWORD_FILE` in the PostgreSQL container points to the same Secret path | Updating the mount does not rotate the database role on the initialized volume. Bootstrap is not a live password-change procedure. | Treat delivery, server-side rotation, and fresh authentication as separate checks. |

Catalog imports the ConfigMap via `envFrom` and mounts the Secret as a directory;
it does not claim per-key delivery in the current manifests. As a design check,
limit configuration and secrets to necessary keys and containers; verify
permissions and supported read behavior. A mounted Secret keeps its contents
out of the initial process environment, but processes with file access can
still read it. No generic environment dumps, Secret YAML, or file prints in
submitted evidence.

**Decision prompt:** The directory now points to updated bytes, but a new
connection fails. Is rotation complete? **Solution:** No. Delivery, reload or
reread, and authenticated reconnect are distinct; the role password could still
be unchanged. Record the failed stage and investigate the authorized lab's
configuration without logging sensitive material. This exercise does not perform
rotation, reconnect, or validation of actual permissions or access.

Blank record for another setting: `setting | source/key | env or file | read
occasion | change response | exposure control | expected vs observed`. Mark
runtime-only checks **NOT RUN** unless independently measured.
