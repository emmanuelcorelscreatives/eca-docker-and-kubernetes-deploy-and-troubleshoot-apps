# Stage 8, Lesson 36 — ReplicaSets and Deployments: Desired State, Self-Healing and Rolling Updates

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 8 — Workloads, Multi-Container Pods, Configuration and Health  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0

## What You Practice in This Lesson

1. **Read the Deployment manifest:** `catalog-deploy.yaml` uses `apiVersion: apps/v1` and `kind: Deployment`. `metadata.name` is `catalog`, `metadata.namespace` is `pods-lab`, `spec.replicas` is `2`, and the selector `app: catalog` must match the Pod template labels. The container is `catalog-api`, image `catalog-api:3.1.0`.
2. **Apply it:** `kubectl apply -f catalog-deploy.yaml` creates the Deployment. `kubectl rollout status deployment/catalog -n pods-lab` waits until the desired replicas are available.
3. **Read the three layers:** `kubectl get deploy,rs,pods -n pods-lab -o wide` shows Deployment `catalog` ready `2/2`, ReplicaSet `catalog-7857c6c9d8` with desired `2`, and two catalog Pods each ready `1/1` and `Running`.
4. **Self-healing:** deleting one catalog Pod does not change the desired count. The ReplicaSet creates a replacement with a new name, and `kubectl get deployment catalog -n pods-lab` returns to ready `2/2`.
5. **Rolling update:** `kubectl set image deployment/catalog catalog-api=catalog-api:3.2.0 -n pods-lab` creates ReplicaSet `catalog-6d79cf7cf7` with desired `2` and scales `catalog-7857c6c9d8` to desired `0`. `kubectl rollout history deployment/catalog -n pods-lab` lists revision `1` and revision `2`. `kubectl describe deployment catalog -n pods-lab` shows `RollingUpdate`, `25% max unavailable`, `25% max surge`, and revision `2`.

## Files in This Folder

- `catalog-deploy.yaml` — the Deployment manifest used in the lesson
- `Dockerfile` and `app.py` — Catalog API image `catalog-api:3.1.0`, also tagged `catalog-api:3.2.0` for the rolling update
- `Lesson_36_Cheat_Sheet.pdf` — printable reference cheat sheet
