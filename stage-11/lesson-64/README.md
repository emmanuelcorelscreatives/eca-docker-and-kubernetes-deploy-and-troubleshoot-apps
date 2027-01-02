# Stage 11, Lesson 64 — CRDs and Operators: Extend the Kubernetes API and Install an Operator

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 11 — Release Strategies, Helm, Kustomize, CRDs and Operators (2027)  
**Tools verified:** kubectl, kind cluster `fluency`, catalog-api:3.1.0, cert-manager v1.22.0

## What You Practice in This Lesson

1. **Existing CRDs:** `kubectl get crd` lists Gateway API and cert-manager definitions. `certificates.cert-manager.io` is group cert-manager.io, Namespaced, kind Certificate, version v1.
2. **CatalogApp CRD:** `catalogapp-crd.yaml` adds `catalogapps.academy.emmanuelcorels.com`. The schema requires `spec.image` and `spec.replicas`. Printer columns show Image, Replicas, and Observed.
3. **Custom resource:** `catalogapp.yaml` creates CatalogApp `catalog` with image `catalog-api:3.1.0` and replicas 1. Observed stays empty until an operator writes status.
4. **Schema rejection:** `catalogapp-invalid.yaml` omits replicas. The API returns `spec.replicas: Required value`.
5. **Operator:** `operator-rbac.yaml`, the `catalog-operator` ConfigMap, and `operator-deploy.yaml` install a controller that creates Deployment `catalogapp-catalog` at 1/1 and writes observed 1.
6. **Reconcile:** `catalogapp-scale.yaml` sets replicas to 2. The Deployment becomes 2/2, and observed becomes 2.
7. **Production operator:** cert-manager in namespace `cert-manager` has controller, cainjector, and webhook at 1/1. Certificate `catalog-ca` is Ready True.

## Setup

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-11/lesson-64
```

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 64 cheat sheet](Lesson_64_Cheat_Sheet.pdf).
