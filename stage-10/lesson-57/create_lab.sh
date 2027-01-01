#!/bin/bash
set -euo pipefail
export PATH=/workspace/docker29-l9/docker:$PATH
export DOCKER_HOST=unix:///tmp/docker29-l31/docker.sock
export KUBECONFIG=/tmp/l57-kubeconfig
cd /workspace/docker-k8s-2027-lesson-57/lab
kind create cluster --name nodes57 --image kindest/node:v1.37.0 --config kind-nodes57.yaml --kubeconfig /tmp/l57-kubeconfig
kind load docker-image catalog-api:3.2.0 --name nodes57
kubectl get nodes -o wide
kubectl wait --for=condition=Ready nodes --all --timeout=120s
docker stop nodes57-worker2
kubectl delete node nodes57-worker2
kubectl get nodes -o wide
