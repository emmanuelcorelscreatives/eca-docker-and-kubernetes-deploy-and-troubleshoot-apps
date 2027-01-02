# Stage 11, Lesson 61 — Kustomize: Bases, Overlays and Patches for Dev, Staging and Production

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 11 — Release Strategies, Helm, Kustomize, CRDs and Operators (2027)  
**Tools verified:** kubectl v1.38.0 with Kustomize v5.8.3, kind cluster `fluency`, catalog-api:3.1.0 and catalog-api:3.2.0

## What You Practice in This Lesson

1. **Shared base:** `base/kustomization.yaml` lists `deployment.yaml` and `service.yaml`. The base Deployment `catalog` has 1 replica, image `catalog-api:3.1.0`, and `APP_ENV=base`.
2. **Dev overlay:** `namePrefix: dev-`, label `env=dev` with `includeSelectors: true`, and 1 replica. The patch sets `APP_ENV=dev`. The rendered Deployment is `dev-catalog`, image `catalog-api:3.1.0`.
3. **Staging overlay:** `namePrefix: staging-`, 2 replicas, and `images` sets `catalog-api` to `3.2.0`. The patch sets `APP_ENV=staging`. The rendered Deployment is `staging-catalog`.
4. **Production overlay:** `namePrefix: prod-`, 3 replicas, and image `catalog-api:3.2.0`. The patch sets `APP_ENV=production`. The rendered Deployment is `prod-catalog`.
5. **Apply:** `kubectl apply -k` creates the three overlays in namespace `kustomize-lab`. Ready replicas are dev 1/1, staging 2/2, and production 3/3.
6. **Check:** EndpointSlice address counts are 1, 2, and 3. Requests from `kustomize-client` return version 3.1.0 from `dev-catalog`, version 3.2.0 from `staging-catalog`, and version 3.2.0 from `prod-catalog`.

## Setup

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-11/lesson-61
kubectl apply -f namespace.yaml
```

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 61 cheat sheet](Lesson_61_Cheat_Sheet.pdf).
