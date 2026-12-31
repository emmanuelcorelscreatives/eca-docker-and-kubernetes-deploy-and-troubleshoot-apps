# Lesson 27 — Why Kubernetes: From One Docker Host to a Self-Healing Cluster

**Stage 7: Kubernetes Architecture and Local Clusters (2027)** — *Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)*

## What You Demonstrate Live
1. **Single Docker host limits & restart policy ceiling**:
   - Kill a single container with no restart policy (`docker kill catalog-single`) — stays `Exited (137)`, nothing reschedules it.
   - Run with `--restart unless-stopped` and trigger `/crash` — recovers locally (`RestartCount=1`), proving both what Docker alone can do and its hard ceiling (no cross-host rescheduling, single point of failure, manual scaling & rollouts).
2. **Pinned, checksum-verified `kubectl v1.38.0` & `kind v0.33.0` preview** (full from-scratch install is in Lesson 29).
3. **Declarative Deployment & live self-healing on `kind`**:
   - Apply `catalog-deployment.yaml` (3 replicas, `RollingUpdate` with `maxUnavailable: 0` / `maxSurge: 1`, `readinessProbe`, ClusterIP `Service`).
   - Delete a running Pod and watch the ReplicaSet reconciliation loop create a healthy replacement in ~4 seconds (`kubectl get pods -l app=catalog-api -w`).
4. **Declarative scaling & zero-downtime rolling update**:
   - Scale to 5 replicas (`kubectl scale deployment/catalog-api --replicas=5`).
   - Roll out `catalog-api:2.7.1` with `kubectl set image`, `kubectl rollout status`, and `kubectl rollout history`.
5. **When NOT to use Kubernetes** — honest guidance on when Docker Compose or a managed PaaS is the smarter engineering choice.

## Files
- `app.py` — Catalog API with `/health`, `/`, `/crash`, and clean `SIGTERM` handling
- `Dockerfile` — Minimal Python 3.13 Alpine non-root image (`USER 10001:10001`) supporting `APP_VERSION` build arg (`2.7.0` and `2.7.1`)
- `catalog-deployment.yaml` — Kubernetes `Deployment` (3 replicas, readinessProbe, RollingUpdate) + `Service`
- `Lesson_27_Cheat_Sheet.pdf` — Printable Stage 7 Lesson 27 reference sheet
