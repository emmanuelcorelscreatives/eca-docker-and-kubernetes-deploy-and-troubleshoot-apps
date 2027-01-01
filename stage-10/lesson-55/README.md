# Stage 10, Lesson 55 — Scheduling: Node Selectors, Affinity, Taints, Tolerations and Topology Spread

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 10 — Storage, Scheduling, Quotas, Scaling and Rollbacks (2027)  
**Tools verified:** kubectl, kind cluster `sched55`, Kubernetes v1.37.0, catalog-api:3.2.0

## Cluster setup

The single-node fluency cluster cannot show topology spread dividing Pods across nodes. This lesson uses a dedicated kind cluster named `sched55`, with one control plane and two workers, on the same Docker daemon and kind tooling. Its kubeconfig is `/tmp/l55-kubeconfig`, so the fluency cluster is not changed.

```bash
kind create cluster --name sched55 --image kindest/node:v1.37.0 --config kind-sched55.yaml --kubeconfig /tmp/l55-kubeconfig
kind load docker-image catalog-api:3.2.0 --name sched55
export KUBECONFIG=/tmp/l55-kubeconfig
```

The control plane keeps the taint `node-role.kubernetes.io/control-plane:NoSchedule`, so ordinary Pods land on the two workers.

## What You Practice in This Lesson

1. **Node labels:** `sched55-worker` is labeled `disktype=ssd` and `topology.kubernetes.io/zone=zone-a`. `sched55-worker2` is labeled `disktype=nvme` and `topology.kubernetes.io/zone=zone-b`.
2. **Node selectors:** `catalog-selector-ssd` runs on `sched55-worker`. `catalog-selector-nvme` runs on `sched55-worker2`. `catalog-selector-miss` asks for `disktype=hdd` and stays Pending.
3. **Node affinity:** required affinity for `disktype` In `ssd` runs on `sched55-worker`. Preferred affinity for `nvme` runs on `sched55-worker2`.
4. **Taints and tolerations:** `sched55-worker` is tainted `dedicated=catalog:NoSchedule`. `catalog-no-toleration` stays Pending. `catalog-toleration` runs on `sched55-worker`.
5. **Topology spread:** four `spread-host` replicas land two on each worker by hostname. Four `spread-zone` replicas land two on each worker by zone. `nodeTaintsPolicy: Honor` keeps the tainted control plane out of the skew calculation.

## Setup

```bash
export KUBECONFIG=/tmp/l55-kubeconfig
cd stage-10/lesson-55
```

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 55 cheat sheet](Lesson_55_Cheat_Sheet.pdf).
