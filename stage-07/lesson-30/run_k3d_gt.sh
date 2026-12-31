#!/usr/bin/env bash
set -euo pipefail
export DOCKER_HOST=unix:///tmp/docker29-l30/docker.sock
export PATH=/workspace/docker29-l9/docker:/usr/local/bin:/usr/bin:/bin
export KUBECONFIG=/tmp/l30-kubeconfig-k3d

echo "=== K3D CLUSTER CREATE (K3S IN DOCKER) ==="
T0=$(date +%s)
k3d cluster create k3s-lab --agents 1 --port "18090:80@loadbalancer" --k3s-arg "--flannel-backend=host-gw@server:*" --wait
T1=$(date +%s)
echo "K3D_START_SECONDS=$((T1 - T0))"

echo "=== K3D CLUSTER LIST ==="
k3d cluster list

echo "=== K3D NODES & CONTAINER RUNTIME ==="
kubectl wait --for=condition=Ready nodes --all --timeout=90s
kubectl get nodes -o wide

echo "=== K3D BUILT-IN TRAEFIK & LOCAL-PATH STORAGE ==="
kubectl get pods -A -o wide
kubectl get storageclass

echo "=== LOAD & DEPLOY SAME CATALOG-API:3.0.0 ON K3D ==="
k3d image import catalog-api:3.0.0 -c k3s-lab
kubectl apply -f /workspace/docker-k8s-2027-lesson-30/lab/catalog-deployment.yaml
kubectl rollout status deployment/catalog-api --timeout=120s
kubectl get deploy,pods,svc -o wide

echo "=== K3D DOCKER STATS ==="
docker stats --no-stream --format "table {{.Name}}	{{.CPUPerc}}	{{.MemUsage}}	{{.MemPerc}}	{{.PIDs}}"

echo "=== K3D POD HEALTH CHECK ==="
POD=$(kubectl get pod -l app=catalog-api -o jsonpath='{.items[0].metadata.name}')
kubectl exec "$POD" -- python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8080/health').read().decode())"

echo "=== K3D CLEANUP ==="
k3d cluster delete k3s-lab
docker builder prune -f >/dev/null 2>&1 || true
docker image prune -f >/dev/null 2>&1 || true
df -h /workspace /
echo "K3D_GT_DONE"
