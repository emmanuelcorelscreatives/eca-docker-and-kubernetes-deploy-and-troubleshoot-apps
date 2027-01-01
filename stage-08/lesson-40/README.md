# Stage 8, Lesson 40 — Health Probes and Graceful Shutdown: Startup, Readiness and Liveness Checks

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 8 — Workloads, Multi-Container Pods, Configuration and Health  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0

## What You Practice in This Lesson

1. **Read the probe manifest:** `catalog-probes.yaml` sets `terminationGracePeriodSeconds: 30`. `startupProbe`, `readinessProbe`, and `livenessProbe` each use `httpGet` on path `/health` and port `8080`. The startup probe checks every 2 seconds and allows 15 failures. The readiness probe checks every 5 seconds with failure threshold 3. The liveness probe checks every 10 seconds with failure threshold 3. `lifecycle.preStop` runs `sleep 5` before SIGTERM.
2. **Apply the probes:** `kubectl apply -f catalog-probes.yaml` replies `pod/catalog-probes created`. `kubectl get pods -n pods-lab -l app=catalog-probes` shows `catalog-probes` ready `1/1` and `Running`. Describe shows the three probes, `Ready: True`, and restart count 0. `kubectl exec catalog-probes -n pods-lab -- wget -qO- http://127.0.0.1:8080/health` returns JSON with `status` `ok` and `service` `catalog-api`.
3. **Protect a slow start:** `catalog-slow-start.yaml` sleeps 8 seconds before starting the catalog API, and it defines a startup probe. Shortly after apply, the Pod is `0/1` and `Running`. After the application starts, it is `1/1` and the restart count stays 0. Describe shows `Startup probe failed` with `connection refused`.
4. **Compare liveness and readiness failures:** `catalog-no-startup.yaml` sleeps 20 seconds and has no startup probe. Liveness fails with connection refused, the container is restarted, the last state exit code is 137, and the restart count is 1. `catalog-not-ready.yaml` uses a readiness exec check for `/tmp/catalog-ready`, which is not created. The Pod stays `0/1` and `Running` with restart count 0. Readiness removes traffic. It does not restart the process.
5. **Shut down gracefully:** follow `kubectl logs -f catalog-probes -n pods-lab`, then `kubectl delete pod catalog-probes -n pods-lab`. The delete waits about 6 seconds for the preStop sleep. The log prints `[catalog-api] SIGTERM received, shutting down cleanly`.

## Files in This Folder

- `catalog-probes.yaml` — startup, readiness, and liveness probes, plus preStop and a 30 second grace period
- `catalog-slow-start.yaml` — a slow start protected by a startup probe
- `catalog-no-startup.yaml` — a slow start with only a liveness probe
- `catalog-not-ready.yaml` — a readiness failure that leaves the container running
- `Dockerfile` and `app.py` — Catalog API image `catalog-api:3.1.0`
- `Lesson_40_Cheat_Sheet.pdf` — printable reference cheat sheet
