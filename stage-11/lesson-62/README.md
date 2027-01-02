# Stage 11, Lesson 62 — Helm 4: Install Charts, Values and Templates, Upgrade and Roll Back Releases

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 11 — Release Strategies, Helm, Kustomize, CRDs and Operators (2027)  
**Tools verified:** Helm v4.3.3, kubectl, kind cluster `fluency`, catalog-api:3.1.0 and catalog-api:3.2.0

## What You Practice in This Lesson

1. **Chart:** `catalog/Chart.yaml` is apiVersion v2, chart version 0.1.0, and appVersion 3.1.0. `values.yaml` sets replicaCount 1 and image tag 3.1.0.
2. **Templates:** The Deployment and Service names come from the release name. Placeholders read replicaCount, the image repository and tag, and the Service ports from values.
3. **Render:** `helm lint ./catalog` reports 1 chart linted and 0 failures. `helm template` prints replicas 1 and image `catalog-api:3.1.0` without creating a release.
4. **Install:** `helm install` creates release `catalog` at revision 1. The Deployment is 1/1, and the response is version 3.1.0.
5. **Upgrade:** `values-upgrade.yaml` sets replicaCount 2 and image tag 3.2.0. Revision 2 is deployed, the Deployment is 2/2, and the response is version 3.2.0. The chart appVersion stays 3.1.0.
6. **Rollback:** `helm rollback catalog 1` creates revision 3 with description `Rollback to 1`. The Deployment returns to 1/1, and the response returns to version 3.1.0.

## Setup

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-11/lesson-62
kubectl apply -f namespace.yaml
```

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 62 cheat sheet](Lesson_62_Cheat_Sheet.pdf).
