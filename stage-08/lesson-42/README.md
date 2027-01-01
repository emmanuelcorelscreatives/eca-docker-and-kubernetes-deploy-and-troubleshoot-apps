# Stage 8, Lesson 42 — Troubleshooting Drill: Pending Pods, CrashLoopBackOff and Failing Probes

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 8 — Workloads, Multi-Container Pods, Configuration and Health  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0

## What You Practice in This Lesson

1. **Pending:** Read `catalog-pending.yaml`. `nodeSelector` requires `disk: nvme-missing`. Apply it. `kubectl get pod $POD -n pods-lab` shows `0/1` and `Pending`. Describe and events show `Warning FailedScheduling` because the node did not match the Pod's node selector. Logs are empty because the container never started.
2. **Fix Pending:** `catalog-pending-fixed.yaml` removes the node selector. A Pod nodeSelector cannot be changed in place, so delete `catalog-pending`, then apply the fixed manifest. The Pod becomes `1/1 Running`.
3. **CrashLoopBackOff:** Read `catalog-crash.yaml`. The command prints `catalog-api failed to start: missing required setting` and exits with code 1. Wait until `kubectl get pod $POD -n pods-lab` shows `CrashLoopBackOff`. Describe shows exit code 1 and `Warning BackOff`. Current logs and `logs --previous` print the same failure message.
4. **Fix CrashLoopBackOff:** `catalog-crash-fixed.yaml` removes the failing command. Delete the crashing Pod, apply the fixed manifest, and confirm `1/1 Running` with restart count 0. Logs show the catalog API listening on port 8080.
5. **Failing readiness probe:** Read `catalog-bad-probe.yaml`. Readiness checks `/health` on port `8081`, while the catalog API listens on `8080`. The Pod stays `Running` but ready `0/1`. Describe shows readiness on port 8081, and events show `Warning Unhealthy` with connection refused. `logs --previous` reports that no previous terminated container is found. The fixed manifest checks readiness on port `8080`. After delete and apply, the Pod is `1/1 Running`, and `/health` returns status `ok`.

## Files in This Folder

- `catalog-pending.yaml` — Pod that stays Pending because of an unmatched node selector
- `catalog-pending-fixed.yaml` — same Pod without the node selector
- `catalog-crash.yaml` — Pod whose command exits with code 1
- `catalog-crash-fixed.yaml` — same Pod without the failing command
- `catalog-bad-probe.yaml` — Pod whose readiness probe checks port 8081
- `catalog-bad-probe-fixed.yaml` — same Pod with readiness on port 8080
- `Dockerfile` and `app.py` — Catalog API image `catalog-api:3.1.0`
- `Lesson_42_Cheat_Sheet.pdf` — printable reference cheat sheet
