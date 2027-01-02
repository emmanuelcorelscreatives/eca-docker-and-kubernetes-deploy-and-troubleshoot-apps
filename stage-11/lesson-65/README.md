# Stage 11, Lesson 65 — API Deprecations: apiVersion Changes, Release Notes and Checking with Pluto

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 11 — Release Strategies, Helm, Kustomize, CRDs and Operators (2027)  
**Tools verified:** kubectl client v1.38.0, kind cluster `fluency` server v1.37.0, Pluto v5.24.7

## What You Practice in This Lesson

1. **Served apiVersions:** `kubectl api-versions` lists apps/v1, batch/v1, networking.k8s.io/v1, and policy/v1. extensions/v1beta1 is not served.
2. **Current Deployment:** `deployment-current.yaml` uses apps/v1, names catalog-current, and uses image catalog-api:3.1.0.
3. **Removed Deployment:** `deployment-removed.yaml` still says kind Deployment, but apiVersion is extensions/v1beta1. The API server rejects it: no matches for kind "Deployment" in version "extensions/v1beta1".
4. **Removed Ingress:** `ingress-removed.yaml` uses networking.k8s.io/v1beta1 and is rejected: no matches for kind "Ingress" in version "networking.k8s.io/v1beta1".
5. **Pluto file scan:** Pluto 5.24.7 reports four removed objects and exits 3. catalog-cron uses batch/v1beta1, replacement batch/v1. catalog-removed uses extensions/v1beta1, replacement apps/v1. catalog-ingress uses networking.k8s.io/v1beta1, replacement networking.k8s.io/v1. catalog-pdb uses policy/v1beta1, replacement policy/v1.
6. **Release history:** The wide output shows catalog-removed deprecated in v1.9.0 and removed in v1.16.0, catalog-ingress deprecated in v1.19.0 and removed in v1.22.0, and catalog-cron and catalog-pdb deprecated in v1.21.0 and removed in v1.25.0.
7. **Fixes:** `deployment-fixed.yaml` uses apps/v1 and keeps the selector matched to the template labels. `ingress-fixed.yaml` uses networking.k8s.io/v1, pathType Prefix, and backend Service catalog port 80. The fixed CronJob uses batch/v1 and the fixed PodDisruptionBudget uses policy/v1. All four objects are created.
8. **Cluster scan:** `pluto detect-all-in-cluster` and `pluto detect-api-resources` report no resources with known deprecated apiVersions. The removed files remain on disk, so scan files before you apply them and scan the live cluster separately.

## Setup

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-11/lesson-65
```

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 65 cheat sheet](Lesson_65_Cheat_Sheet.pdf).
