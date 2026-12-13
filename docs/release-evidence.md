# Catalog release and handover exercise

Use only an isolated lab. This guide does not enable a CI workflow or publish
an image. Follow the [Compose setup](local-stack.md) and the
[Kubernetes lab](kubernetes-lab.md) before gathering runtime evidence.

## Gate order and expected results

| Gate | Check | Expected result |
| --- | --- | --- |
| Source | Run the offline unit suite and record the exact source revision | All checks pass; source tree used for the build is identified |
| Build | Build with the root Dockerfile, record image identity, review scan results | Running non-root image; release references use the tested registry digest, not `:local` |
| Deploy | Verify lab context, namespace, references and proposed changes; then check rollout | `supplied-app` two Ready replicas, Ready endpoint(s), PostgreSQL claim Bound |
| Health | Compare `/health/startup`, `/health/ready`, and `/health/live` on the intended revision | HTTP 200 when prepared, datastore usable and handler responsive |
| Existing data | Read `/records/release-sentinel` before and after deployment, without reseeding | `release-sentinel-v1` before and after |
| New user flow | PUT a unique synthetic run record and GET its exact bytes | HTTP 200 on both requests and exact byte match |

Create the sentinel once with `./bin/seed` at initial setup, never between the
before and after reads. In the dedicated lab, with the port-forward documented
in the Kubernetes guide already active, use this POSIX-shell check. Give `key`
a new identifier for each run so stale test records cannot satisfy the check:

```sh
set -eu
url=http://127.0.0.1:18081
key=student-run-001
value=synthetic-run-001
[ "$(curl -fsS --max-time 5 "$url/health")" = ready ]
[ "$(curl -fsS --max-time 5 "$url/records/release-sentinel")" = release-sentinel-v1 ]
[ "$(curl -sS --max-time 5 -o /dev/null -w '%{http_code}' "$url/records/$key")" = 404 ]
[ "$(curl -fsS --max-time 5 -X PUT -H 'Content-Type: text/plain' --data-binary "$value" "$url/records/$key")" = stored ]
[ "$(curl -fsS --max-time 5 "$url/records/$key")" = "$value" ]
printf '%s\n' 'PASS: health, original sentinel and synthetic user flow'
```

Reestablish a disconnected port-forward after app replacement; the original
forward may have targeted an old Pod. Verify rollout and EndpointSlices as
separate checks; one request through a port-forward is not multi-replica proof.
Unlike the lesson's single-image smoke example, Catalog readiness requires a
reachable initialized datastore. Hosted staging requires a separately reviewed
least-privilege identity and an actual promoted digest; neither is supplied here.

## Exercise: rollback decision

A rollout completes; `/health/live` is 200. The old sentinel remains readable,
but the new version returns a different body for a normal user read. What should
the second operator record, and what should they verify if rolling back?

**Worked solution:** Fail the user-flow gate, record timestamps and sanitized
request results, and compare the actual image identity with the reviewed
release. If the app-only change is implicated, the lab operator can restore the
previous verified app digest/revision under the lab's rollback procedure. Do not
restore, reset, or roll back PostgreSQL merely because an app check failed.
After an app rollback, verify the running image/revision, rollout, Ready
endpoints, the original sentinel and a new synthetic write/read. Record that
the attempted release failed even if recovery passed. Ensure the reviewed
manifest now describes the recovery version rather than silently leaving the
bad version as desired state. If the sentinel itself is missing, pause for data
investigation rather than hiding the failure by reseeding.

## Handover

Give the next operator the source revision, tested digest, local setup choices
(no credential values), context, resource names and architecture map. Attach
redacted outputs for the manifest/rollout checks, before/after sentinel, unique
user-flow check, and the actual incident diagnosis and recovery timeline.
Record data-Pod replacement and logical restore as separate observations.
Mark any skipped step `not run`, including registry promotion, hosted CI,
backup/restore, or rollback when not performed. A screenshot of a Ready Pod or
an offline unit-test pass alone is not an end-to-end acceptance result.
