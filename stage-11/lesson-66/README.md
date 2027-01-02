# Stage 11, Lesson 66 — Troubleshooting Drill: Failed Helm Upgrades, Bad Overlays and Stuck CRDs

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 11 — Release Strategies, Helm, Kustomize, CRDs and Operators (2027)  
**Tools verified:** kubectl, kind cluster `fluency`, Helm 4.3.3, Kustomize

## What You Practice in This Lesson

1. **Challenge first:** In namespace `drill66-lab`, Helm release `catalog` is revision 2 and failed. Deployment `catalog` is 1/1 ready, and Deployment `dev-catalog` is 0/1 available. CustomResourceDefinition `drillitems.academy.example` is still present after deletion was requested.
2. **Failed Helm upgrade:** `helm history catalog -n drill66-lab` shows revision 1 deployed with description Install complete, and revision 2 failed because Deployment catalog was not ready. Revision 2 stored image tag 9.9.9. The new Pod uses `catalog-api:9.9.9` and is ImagePullBackOff. The previous catalog Pod stays 1/1 Running on `catalog-api:3.1.0`.
3. **Helm rollback:** `helm rollback catalog 1 -n drill66-lab` prints Rollback was a success. Revision 1 is superseded, revision 2 stays failed, and revision 3 is deployed with description Rollback to 1. `helm list` shows revision 3 deployed. Deployment catalog uses `catalog-api:3.1.0`, and the 9.9.9 Pod is gone.
4. **Bad dev overlay:** `overlays/dev/bad-patch.yaml` names container `catalog-api-typo` with image `catalog-api:3.2.0`. A strategic merge patch matches containers by name, so the overlay adds a second container. `dev-catalog` then has `catalog-api-typo` on `catalog-api:3.2.0` and `catalog-api` on `catalog-api:3.1.0`, and it is 0/1 available. The Pod is 1/2 Error. The extra container listens on port 8080, and `catalog-api` fails with `OSError: [Errno 98] Address in use`.
5. **Overlay fix:** Copy `solution/fixed-patch.yaml` over `overlays/dev/bad-patch.yaml` and apply the dev overlay again. The fixed patch names `catalog-api`. `dev-catalog` then has one container, `catalog-api:3.2.0`, and is 1/1 available. The new Pod is 1/1 Running.
6. **Stuck CRD:** `drillitems.academy.example` is still listed, and its deletionTimestamp is set. DrillItem `catalog-item` still has finalizer `academy.example/hold`, so the custom resource cannot be deleted and the CRD cannot finish terminating.
7. **Release the finalizer:** Remove the finalizer from `catalog-item`. The CRD is then not found, and listing DrillItems fails because the resource is gone.

## Setup

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-11/lesson-66
```

## Stage 11 challenge

This lesson closes Stage 11. Attempt [challenge/README.md](challenge/README.md) before opening [solution/README.md](solution/README.md).

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 66 cheat sheet](Lesson_66_Cheat_Sheet.pdf).
