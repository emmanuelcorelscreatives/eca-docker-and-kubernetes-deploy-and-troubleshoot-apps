# Stage 10, Lesson 51 — PersistentVolumes, PersistentVolumeClaims, StorageClasses and Access Modes

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 10 — Storage, Scheduling, Quotas, Scaling and Rollbacks (2027)  
**Tools verified:** kubectl, kind cluster `fluency`, Kubernetes v1.37.0, local-path provisioner (`rancher.io/local-path`)

## What You Practice in This Lesson

1. **StorageClass:** `standard` uses `rancher.io/local-path`, reclaim policy Delete, and volume binding mode WaitForFirstConsumer.
2. **Dynamic claim before a Pod:** `catalog-data` stays Pending with the event "waiting for first consumer to be created before binding".
3. **Dynamic binding:** After `catalog-writer` is created, `catalog-data` becomes Bound to a 1Gi RWO volume.
4. **Data survives Pod deletion:** `catalog-orders-v1` is still in `/data/orders.txt` after `catalog-writer` is deleted and recreated.
5. **Access modes:** ReadWriteOncePod binds. ReadWriteMany and ReadOnlyMany stay Pending because NodePath only supports ReadWriteOnce and ReadWriteOncePod.
6. **Static binding:** `catalog-static-pv` is Available, then Bound to `catalog-static` without a Pod.
7. **Reclaim policies:** Deleting `catalog-retain` leaves its volume Released. Deleting `catalog-data` removes the Delete volume.
8. **Pending diagnosis:** `catalog-missing-class` stays Pending because StorageClass `fast-missing` was not found. The Pod reports unbound immediate PersistentVolumeClaims.

## Setup

Use the fluency kind cluster.

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-10/lesson-51
```

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 51 cheat sheet](Lesson_51_Cheat_Sheet.pdf).

| Topic | Observed result | Why |
|---|---|---|
| Dynamic PVC before a Pod | catalog-data Pending | WaitForFirstConsumer waits for a consumer Pod |
| Dynamic PVC after catalog-writer | Bound, 1Gi, RWO, Delete | local-path provisioned the volume |
| Pod deletion | orders.txt still catalog-orders-v1 | The file is on the PersistentVolume |
| RWOP | single-rwop Bound | local-path supports ReadWriteOncePod |
| RWX and ROX | shared-rwx and shared-rox Pending | NodePath only supports ReadWriteOnce and ReadWriteOncePod |
| Static PV | catalog-static Bound to catalog-static-pv | Matching class manual, capacity, and access mode |
| Retain | Volume Released | The claim is gone, the volume is kept |
| Delete | Dynamic volume removed | standard reclaim policy is Delete |
| Missing class | catalog-missing-class Pending | storageclass.storage.k8s.io "fast-missing" not found |
