# Stage 10, Lesson 58 — Rollbacks and Rollout Failures: Rollout History, Undo and Stuck Deployments

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 10 — Storage, Scheduling, Quotas, Scaling and Rollbacks (2027)  
**Tools verified:** kubectl, kind cluster `fluency`, Kubernetes v1.37.0, catalog-api:3.1.0, catalog-api:3.2.0

## What You Practice in This Lesson

1. **Revision 1:** `deploy-rollout.yaml` creates `catalog-rollout` with `catalog-api:3.1.0`. The annotation `kubernetes.io/change-cause` labels that revision, and `kubectl rollout history` prints it.
2. **Revision 2:** a merge patch changes the image to `catalog-api:3.2.0` and the change cause together. `kubectl rollout history --revision=1` still shows `catalog-api:3.1.0`, and revision 2 shows `catalog-api:3.2.0`.
3. **Stuck rollout:** a patch to `catalog-api:9.9.9` leaves the new Pod in `ErrImagePull`. The old Pods stay available. `progressDeadlineSeconds: 30` makes `kubectl rollout status` report that the Deployment exceeded its progress deadline, and describe shows `Progressing` `False` with reason `ProgressDeadlineExceeded`.
4. **Undo:** `kubectl rollout undo` restores `catalog-api:3.2.0`. The restored template is recorded as revision 4.
5. **Undo to a revision:** `kubectl rollout undo --to-revision=1` restores `catalog-api:3.1.0` as revision 5.

## Setup

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-10/lesson-58
kubectl apply -f namespace.yaml
```

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 58 cheat sheet](Lesson_58_Cheat_Sheet.pdf).
