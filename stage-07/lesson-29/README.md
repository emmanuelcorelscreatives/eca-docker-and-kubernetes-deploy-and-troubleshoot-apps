# Lesson 29: Install kubectl and kind from Scratch and Create a Multi-Node Local Cluster

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027) — Stage 7
**Instructor:** Emmanuel Corels (Emmanuel Corels Academy)

## What You Build & Verify Live
1. **From-scratch verified install:** download pinned `kubectl v1.38.0` and `kind v0.33.0`, prove a bad SHA-256 checksum fails (`kubectl: FAILED`), verify official checksums (`OK`), install to `/usr/local/bin`, and set up bash completion + the `k` alias.
2. **3-node `kind-config.yaml`:** 1 control-plane + 2 workers, pinned `kindest/node:v1.37.0` node image, and `extraPortMappings` (`127.0.0.1:18089 -> 30080/tcp`).
3. **Inspect from 5 angles:** `kind get clusters`, `kubectl cluster-info`, `kubectl get nodes -o wide`, `kubectl config view --minify`, and `docker ps`.
4. **Local image loading & host reachability:** `kind load docker-image catalog-api:2.9.0 --name dev-cluster`, deploy `catalog-nodeport.yaml`, and `curl -sf http://127.0.0.1:18089/health`.
5. **Common install errors & fixes:** `localhost:8080` connection refused (fix with `kind export kubeconfig`) and `hostPort` conflict (`port is already allocated`).
6. **Disposable cluster lifecycle:** `kind delete cluster` and clean recreate from `kind-config.yaml`.

## Files in This Folder
- `kind-config.yaml` — 3-node kind cluster config with pinned node image & `extraPortMappings`.
- `kind-conflict.yaml` — minimal config used to demonstrate a `hostPort: 18089` conflict.
- `app.py` & `Dockerfile` — non-root Catalog API (`catalog-api:2.9.0`, UID 10001).
- `catalog-nodeport.yaml` — `catalog-api` Deployment + `catalog-edge` Pod bound to port `30080` on `dev-cluster-worker`.
- `Lesson_29_Cheat_Sheet.pdf` — printable quick reference for Lesson 29.
