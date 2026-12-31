# Stage 7, Lesson 30: minikube, k3s and Docker Desktop Kubernetes — Comparing Local Clusters

In this lesson we install pinned, SHA-256 verified **minikube v1.39.0** and **k3d v5.9.0** (running **k3s v1.35.5+k3s1** inside Docker), deploy the exact same two-replica `catalog-api:3.0.0` Deployment onto **minikube**, **k3d**, and **kind**, and compare real measured startup times, `docker stats` memory/CPU/PIDs, and container runtimes side by side. We also walk through **Docker Desktop Kubernetes** honestly from Docker's official documentation (`Enable Kubernetes`, `kubeadm` vs `kind` provisioning modes) and finish with a practical decision guide.

## Measured Benchmark (Same `catalog-api:3.0.0` Deployment, 2 Replicas)

| Distribution | Version & Runtime | Startup (Warm) | RAM (`docker stats`) | CPU / PIDs | Built-in Extras |
|---|---|---|---|---|---|
| **kind** (v0.33.0) | K8s `v1.37.0` · `containerd://2.3.4` | 38 s (Ready 17 s) | 599.2 MiB (1 node) | 7.19% / 281 | Minimal upstream CNI + local-path |
| **minikube** (v1.39.0) | K8s `v1.37.0` · `containerd://2.3.4` | 22–25 s cached; 41 s first start | 706 MiB (1 node) | 9.62% / 257 | Addons: `dashboard`, `metrics-server`, `ingress`, `storage-provisioner` |
| **k3d / k3s** (v5.9.0) | `v1.35.5+k3s1` · `containerd://2.2.3-k3s1` | 24 s (2 nodes + LB) | 505.9 MiB total | 7.63% / 131 | Built-in **Traefik** ingress, **local-path** SC, nginx `serverlb` |
| **Docker Desktop K8s** | Official Docs (macOS/Win/Linux Desktop) | GUI toggle (`kind` faster) | Shared Desktop VM | Managed | Settings -> Kubernetes -> Enable Kubernetes (`kubeadm` vs `kind`) |

## Files in This Folder

- `Dockerfile` & `app.py` — Lightweight non-root Python 3.13 `catalog-api:3.0.0` service (`45.7 MB`).
- `catalog-deployment.yaml` — Shared 2-replica `Deployment` + `NodePort` `Service` (port `30080`) deployed identically on every cluster.
- `run_minikube_gt.sh` — End-to-end minikube (Docker driver) benchmark & cleanup script.
- `run_k3d_gt.sh` — End-to-end 2-node k3d (k3s in Docker) benchmark & cleanup script.
- `Lesson_30_Cheat_Sheet.pdf` — Printable reference sheet with commands, benchmark table, and decision guide.
