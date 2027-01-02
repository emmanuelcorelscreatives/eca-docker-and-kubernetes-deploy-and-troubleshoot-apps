# Stage 10, Lesson 59 — Troubleshooting Drill: PVC Pending, Quota Rejections and Unschedulable Pods

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 10 — Storage, Scheduling, Quotas, Scaling and Rollbacks (2027)  
**Tools verified:** kubectl, kind cluster `fluency`, Kubernetes v1.37.0, catalog-api:3.2.0

## What You Practice in This Lesson

1. **PVC Pending:** `pending-pvc.yaml` creates `catalog-data` with `storageClassName: fast-missing`. The claim stays Pending, and `kubectl describe pvc` shows `ProvisioningFailed`: `storageclass.storage.k8s.io "fast-missing" not found`. The consumer Pod `catalog-data-user` stays Pending with `FailedScheduling` and the message `pod has unbound immediate PersistentVolumeClaims`.
2. **Claim fix:** `storageClassName` cannot be changed on an existing claim. Delete the Pod, delete the claim, and recreate `catalog-data` from `fixed-pvc.yaml` with `storageClassName: standard`. The claim becomes Bound, 1Gi, ReadWriteOnce, and the consumer Pod becomes Running.
3. **Quota rejection:** `drill-quota` limits pods to 4, `requests.cpu` to 200m, and `requests.memory` to 128Mi. `catalog-over-quota` requests 400m CPU and is rejected at admission: `exceeded quota: drill-quota, requested: requests.cpu=400m, used: requests.cpu=0, limited: requests.cpu=200m`. The Pod is never created, so it does not appear as Pending.
4. **Quota fit:** `catalog-fits-quota` requests 100m CPU and 64Mi memory and is created. `kubectl describe quota` shows pods 2 of 4, `requests.cpu` 100m of 200m, and `requests.memory` 64Mi of 128Mi.
5. **Unschedulable Pod:** `catalog-unschedulable` sets `nodeSelector: disktype: hdd` and stays Pending. `FailedScheduling` says `1 node(s) didn't match Pod's node affinity/selector`. `kubectl get nodes --show-labels` shows that `fluency-control-plane` has no `disktype` label.
6. **Selector fix:** delete `catalog-unschedulable` and create `catalog-schedulable` with the same image and requests but no node selector. It runs on `fluency-control-plane`.

## Setup

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-10/lesson-59
kubectl apply -f namespace.yaml
```

## Stage 10 challenge

This lesson closes Stage 10. Attempt [challenge/README.md](challenge/README.md) before opening [solution/README.md](solution/README.md).

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 59 cheat sheet](Lesson_59_Cheat_Sheet.pdf).
