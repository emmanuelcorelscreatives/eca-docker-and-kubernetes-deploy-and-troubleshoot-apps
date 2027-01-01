# Stage 10, Lesson 57 — Node Autoscaling: Cluster Autoscaler Concepts and a Local Scale-Out Walkthrough

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 10 — Storage, Scheduling, Quotas, Scaling and Rollbacks (2027)  
**Tools verified:** kubectl, kind cluster `nodes57`, Kubernetes v1.37.0, catalog-api:3.2.0

## Cluster setup

Cluster Autoscaler needs a cloud provider, so this lesson shows the same scale-out and scale-in sequence on a local kind cluster. `create_lab.sh` creates `nodes57` with one control plane and two workers, loads `catalog-api:3.2.0`, then stops `nodes57-worker2` and deletes its Node object. Starting that stopped worker later stands in for a cloud provider adding a machine.

```bash
export PATH=/workspace/docker29-l9/docker:$PATH
export DOCKER_HOST=unix:///tmp/docker29-l31/docker.sock
export KUBECONFIG=/tmp/l57-kubeconfig
cd stage-10/lesson-57
bash create_lab.sh
```

## What You Practice in This Lesson

1. **One replica:** `catalog-nodes` starts with 1 replica on `nodes57-worker`. Required pod anti-affinity on `kubernetes.io/hostname` allows only one Pod with `app: catalog-nodes` on each node.
2. **Pending replica:** scaling to 2 replicas leaves the second Pod Pending. The control plane rejects it because of its taint, and the first worker already runs a matching Pod.
3. **Worker online:** `docker start nodes57-worker2` brings the stopped worker back. After it becomes Ready, the scheduler places the Pending Pod on `nodes57-worker2`.
4. **Drain blocked:** a PodDisruptionBudget with `maxUnavailable: 0` sets allowed disruptions to 0. `kubectl drain` cordons `nodes57-worker2` and then fails because the eviction API rejects the eviction.
5. **Scale down:** after the budget is deleted and the Deployment returns to 1 replica, the drain succeeds. Stopping the worker and deleting the Node object removes that capacity.
6. **Label mismatch:** `catalog-gpu` requires `accelerator: nvidia` and stays Pending. Another ordinary worker would not place it.

## Setup

```bash
export KUBECONFIG=/tmp/l57-kubeconfig
cd stage-10/lesson-57
```

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 57 cheat sheet](Lesson_57_Cheat_Sheet.pdf).
