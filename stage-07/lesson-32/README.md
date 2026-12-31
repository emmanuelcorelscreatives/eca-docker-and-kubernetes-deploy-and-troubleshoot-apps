# Stage 7, Lesson 32 — A Troubleshooting Method: Start from the Symptom and Follow the Evidence

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Tools verified:** `kubectl v1.38.0`, `kind v0.33.0`, `kindest/node:v1.37.0`

## What You Practice in This Lesson

1. **Healthy baseline:** in namespace `troubleshoot`, confirm two Catalog API replicas are Running, the Service ClusterIP is `10.96.131.20`, and endpoints are `10.244.0.10:8080` and `10.244.0.11:8080`.
2. **Method:** write the symptom, read status with `kubectl get`, read events with `kubectl describe`, read logs when the container started and failed, compare selectors and endpoints when Pods are healthy, then fix and verify the same evidence.
3. **ImagePullBackOff:** `catalog-bad-image-deploy.yaml` requests `catalog-api:3.1.9`. The new Pod stays at 0 restarts. Events show the pull failed. Restore `catalog-api:3.1.0` with `catalog-deploy-only.yaml`.
4. **CrashLoopBackOff:** `catalog-crash-deploy.yaml` starts `catalog-api:3.1.0` and exits. Logs and previous logs print `catalog failed to load config`.
5. **Empty endpoints:** `catalog-service-bad-selector.yaml` sets selector `app=catalog-api-v2` while Pods stay labeled `app=catalog-api`. Restore `catalog-service.yaml`.

## Files in This Folder

- `Dockerfile` and `app.py` — Catalog API (`catalog-api:3.1.0`)
- `catalog-deploy-only.yaml` — healthy 2-replica Deployment, image `catalog-api:3.1.0`
- `catalog-bad-image-deploy.yaml` — Deployment that requests missing tag `catalog-api:3.1.9`
- `catalog-crash-deploy.yaml` — Deployment whose command prints `catalog failed to load config` and exits 1
- `catalog-service.yaml` — ClusterIP Service with selector `app=catalog-api`
- `catalog-service-bad-selector.yaml` — ClusterIP Service with selector `app=catalog-api-v2`
- `Lesson_32_Cheat_Sheet.pdf` — printable reference cheat sheet
