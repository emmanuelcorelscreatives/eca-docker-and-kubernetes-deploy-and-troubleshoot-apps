# Stage 8, Lesson 41 — Milestone 4 — Deploy Catalog on Kubernetes with Config, Secrets and Probes

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 8 — Workloads, Multi-Container Pods, Configuration and Health  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0

## What You Practice in This Lesson

1. **Read the ConfigMap and the Secret:** `catalog-config.yaml` stores `APP_VERSION: "3.8.0"`, `CATALOG_MODE: "training"`, and `catalog.properties`. `catalog-secret.yaml` uses `type: Opaque` and `stringData` for `DB_USER: catalog_app` and `DB_PASSWORD: training-pass-39`. These Secret values are lab placeholders.
2. **Read the milestone Deployment line by line:** `catalog-milestone.yaml` is `apps/v1`, `kind: Deployment`, named `catalog-milestone` in `pods-lab`, with `replicas: 2`. The selector and the Pod template share `app: catalog-milestone`. `terminationGracePeriodSeconds: 30`. `envFrom` loads `catalog-config` and `catalog-secret`. Startup, readiness, and liveness probes each use `httpGet` on `/health` port `8080`. `lifecycle.preStop` runs `sleep 5`.
3. **Confirm the dependencies, then deploy:** `kubectl get configmap catalog-config -n pods-lab` shows data `3`. `kubectl get secret catalog-secret -n pods-lab` shows type `Opaque` and data `2`. `kubectl apply -f catalog-milestone.yaml` creates the Deployment. Both replicas become ready `1/1` and `Running`, and the Deployment shows ready `2/2`.
4. **Verify probes and environment:** describe shows the three probes and `Environment Variables from` `catalog-config` and `catalog-secret`, both optional false. `printenv` shows `APP_VERSION` `3.8.0`, `CATALOG_MODE` `training`, `DB_USER` `catalog_app`, and `DB_PASSWORD` `training-pass-39`. `/health` returns JSON with `status` `ok` and `version` `3.8.0`.

## Files in This Folder

- `catalog-config.yaml` — ordinary catalog settings
- `catalog-secret.yaml` — lab database user and password
- `catalog-milestone.yaml` — two-replica Deployment with envFrom and the three probes
- `Dockerfile` and `app.py` — Catalog API image `catalog-api:3.1.0`
- `Lesson_41_Cheat_Sheet.pdf` — printable reference cheat sheet
