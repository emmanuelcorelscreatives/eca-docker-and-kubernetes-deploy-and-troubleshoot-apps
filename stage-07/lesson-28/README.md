# Lesson 28: Kubernetes Architecture — API Server, etcd, Scheduler, Controllers and kubelet

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027) — Stage 7
**Instructor:** Emmanuel Corels (Emmanuel Corels Academy)

## What You Inspect Live
1. **Control-plane & system Pods (`kube-system`) + static Pod manifests:** `kube-apiserver`, `etcd`, `kube-scheduler`, `kube-controller-manager`, `coredns`, and `kube-proxy`, plus `/etc/kubernetes/manifests` on `arch-lab-control-plane`.
2. **`kube-apiserver` as the only door:** `kubectl get pods -n kube-system -v=6`, `kubectl get --raw '/readyz?verbose'`, and `kubectl api-resources`.
3. **`etcd` live key read:** executing `etcdctl` inside the `etcd` Pod with the cluster TLS certs to inspect `/registry/deployments/default/catalog-api`.
4. **`kube-scheduler` live decisions:** watching `Scheduled` events on `arch-probe` vs `Pending` + `Warning FailedScheduling` on `arch-gpu-pending` (impossible `nodeSelector: accelerator: nvidia-h200`).
5. **Controllers & `ownerReferences`:** scaling `catalog-api` from 2 to 4 replicas across 2 worker nodes and tracing `Pod -> ReplicaSet -> Deployment`.
6. **Worker node internals:** running `crictl ps` and `systemctl status kubelet` directly inside `arch-lab-worker`.

## Files in This Folder
- `kind-multinode.yaml` — 3-node kind cluster configuration (1 control-plane + 2 workers).
- `app.py` & `Dockerfile` — non-root Catalog API (`catalog-api:2.8.0`, UID 10001).
- `catalog-deploy.yaml` — 2-replica `Deployment` + ClusterIP `Service`.
- `scheduled-pod.yaml` — standalone Pod for observing `Scheduled` events.
- `unschedulable-pod.yaml` — Pod with impossible `nodeSelector` for observing `FailedScheduling`.
- `Lesson_28_Cheat_Sheet.pdf` — printable quick reference for Lesson 28.

## Quick Run
```bash
kind create cluster --config kind-multinode.yaml --wait 120s
docker build -t catalog-api:2.8.0 .
kind load docker-image catalog-api:2.8.0 --name arch-lab
kubectl -n kube-system get pods -o wide
kubectl apply -f catalog-deploy.yaml
```
