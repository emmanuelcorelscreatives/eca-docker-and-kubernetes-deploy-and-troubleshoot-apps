#!/usr/bin/env bash
set -euo pipefail
export DOCKER_HOST=unix:///tmp/docker29-l30/docker.sock
export PATH=/workspace/docker29-l9/docker:/usr/local/bin:/usr/bin:/bin
export KUBECONFIG=/tmp/l30-kubeconfig-mk
export MINIKUBE_HOME=/tmp/l30-minikube-home

echo "=== MINIKUBE START (DOCKER DRIVER) ==="
T0=$(date +%s)
minikube start --driver=docker --profile=mk-lab --container-runtime=containerd --memory=2200mb --cpus=2
T1=$(date +%s)
echo "MINIKUBE_START_SECONDS=$((T1 - T0))"

echo "=== MINIKUBE STATUS ==="
minikube status -p mk-lab

echo "=== MINIKUBE NODES & RUNTIME ==="
kubectl get nodes -o wide

echo "=== MINIKUBE ADDONS LIST ==="
minikube addons list -p mk-lab | head -n 25

echo "=== MINIKUBE ENABLE METRICS-SERVER & DASHBOARD URL ==="
minikube addons enable metrics-server -p mk-lab
minikube addons enable dashboard -p mk-lab
timeout 25s minikube dashboard --url -p mk-lab > /tmp/l30-mk-dash.txt 2>&1 || true
cat /tmp/l30-mk-dash.txt | head -n 10

echo "=== MINIKUBE IP ==="
minikube ip -p mk-lab

echo "=== LOAD & DEPLOY CATALOG-API:3.0.0 ON MINIKUBE ==="
minikube image load catalog-api:3.0.0 -p mk-lab
kubectl apply -f /workspace/docker-k8s-2027-lesson-30/lab/catalog-deployment.yaml
kubectl rollout status deployment/catalog-api --timeout=120s
kubectl get deploy,pods,svc -o wide

echo "=== MINIKUBE SERVICE URL ==="
minikube service catalog-api --url -p mk-lab

echo "=== MINIKUBE DOCKER STATS ==="
docker stats --no-stream --format "table {{.Name}}	{{.CPUPerc}}	{{.MemUsage}}	{{.MemPerc}}	{{.PIDs}}"

echo "=== MINIKUBE POD HEALTH CHECK ==="
POD=$(kubectl get pod -l app=catalog-api -o jsonpath='{.items[0].metadata.name}')
kubectl exec "$POD" -- python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8080/health').read().decode())"

echo "=== MINIKUBE CLEANUP ==="
minikube delete -p mk-lab
docker builder prune -f >/dev/null 2>&1 || true
docker image prune -f >/dev/null 2>&1 || true
df -h /workspace /
echo "MINIKUBE_GT_DONE"
