# Stage 10, Lesson 56 — Workload Scaling: Horizontal Pod Autoscaler and Pod Disruption Budgets

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 10 — Storage, Scheduling, Quotas, Scaling and Rollbacks (2027)  
**Tools verified:** kubectl, kind cluster `fluency`, Kubernetes v1.37.0, metrics-server v0.9.2, catalog-api:3.2.0

## Cluster setup

This lesson uses the fluency kind cluster. The Horizontal Pod Autoscaler reads CPU usage from the Metrics API, so metrics-server must be running before the autoscaler can calculate a replica count.

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
kubectl apply -f metrics-server-components.yaml
kubectl get deployment metrics-server -n kube-system
kubectl top nodes
```

metrics-server v0.9.2 is started with `--kubelet-insecure-tls`, which this local kind cluster needs because the kubelet serving certificate is not signed by the cluster CA.

## What You Practice in This Lesson

1. **Idle autoscaler:** `catalog-scale` starts at 1 replica. `kubectl get hpa` shows `cpu: 0%/50%` and 1 replica, because usage is below the 50 percent target.
2. **Scale up:** replacing the container command with a busy loop raises CPU to about 501 percent of the 100m request. The HPA scales the Deployment to 4 replicas, which is `maxReplicas`.
3. **Scale down:** restoring `sleep 3600` drops CPU back to about 0 percent. After the 30 second scale-down stabilization window, the Deployment returns to 1 replica.
4. **Eviction allowed:** `catalog-pdb` runs 3 replicas behind a PodDisruptionBudget with `minAvailable: 2`. Allowed disruptions is 1, and the eviction API returns Success.
5. **Eviction blocked:** scaling `catalog-pdb` to 2 replicas drops allowed disruptions to 0. The next eviction is rejected with TooManyRequests because it would violate `minAvailable: 2`.

## Setup

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-10/lesson-56
```

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 56 cheat sheet](Lesson_56_Cheat_Sheet.pdf).
