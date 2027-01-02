# Stage 10 Finale Challenge: PVC Pending, Quota Rejections and Unschedulable Pods

Use the fluency kind cluster with `KUBECONFIG=/tmp/l31-kubeconfig`. Work in `stage-10/lesson-59`. Diagnose one failure at a time, name the cause from the object and its events, apply a fix that matches that cause, and confirm the object that failed before moving on.

Start from a clean namespace:

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
kubectl delete namespace drill-lab --ignore-not-found --wait=true
kubectl apply -f namespace.yaml
```

Then diagnose these three faults:

1. Apply `pending-pvc.yaml` and `pvc-pod.yaml`. Record the claim status and the Pod status. Use `kubectl get storageclass`, `kubectl describe pvc catalog-data -n drill-lab`, and `kubectl describe pod catalog-data-user -n drill-lab`. Explain why the claim is Pending even though the consumer Pod already exists, and why the scheduler says the Pod has unbound immediate PersistentVolumeClaims. Fix the claim without editing `storageClassName` in place, then confirm the claim is Bound and the Pod is Running.

2. Apply `quota.yaml`. Read `kubectl describe quota drill-quota -n drill-lab`. Apply `pod-over-quota.yaml` and record the error. Explain why this failure is not a Pending Pod. Then create a Pod that fits the remaining quota and confirm the quota usage.

3. Apply `pod-unschedulable.yaml`. Record the Pod status and node. Read the Pod events and `kubectl get nodes --show-labels`. Explain why free CPU does not schedule this Pod. Replace it with a Pod that can be scheduled, and confirm it is Running on `fluency-control-plane`. Also confirm `catalog-data-user` and `catalog-fits-quota` are still Running.

See `solution/` only after attempting the challenge.
