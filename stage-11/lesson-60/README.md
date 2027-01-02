# Stage 11, Lesson 60 — Blue/Green and Canary Deployments with Services, Labels and Gateway Traffic

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 11 — Release Strategies, Helm, Kustomize, CRDs and Operators (2027)  
**Tools verified:** kubectl, kind cluster `fluency`, Gateway API with Envoy Gateway class `eg`, catalog-api:3.1.0 and catalog-api:3.2.0

## What You Practice in This Lesson

1. **Side by side:** `catalog-blue` runs catalog-api:3.1.0 with `version=blue`, and `catalog-green` runs catalog-api:3.2.0 with `version=green`. Both carry `app=catalog`.
2. **Live Service on blue:** `catalog-live` selects `app=catalog` and `version=blue`. A request from `release-client` returns version 3.1.0.
3. **Switch and rollback:** `live-green.yaml` changes the `catalog-live` selector to `version=green`. After the endpoints settle, the response is version 3.2.0. Applying `live-blue.yaml` again restores version 3.1.0.
4. **Shared canary:** `catalog-shared` selects `app=catalog` only. With four blue Pods and one green Pod, requests include both version 3.1.0 and version 3.2.0. The share follows the ready Pods, and a short sample can differ from that ratio.
5. **Gateway to blue:** `release-gateway` is an HTTP Gateway on class `eg`. `catalog-release` sends weight 100 to `catalog-blue`, and the Gateway response is version 3.1.0.
6. **Weighted canary and completion:** `route-canary.yaml` sets `catalog-blue` weight 80 and `catalog-green` weight 20. A sample of twenty Gateway requests shows both versions. `route-green.yaml` then sets `catalog-green` weight 100, and the next requests all return version 3.2.0.

## Setup

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-11/lesson-60
kubectl apply -f namespace.yaml
```

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 60 cheat sheet](Lesson_60_Cheat_Sheet.pdf).
