# Stage 8, Lesson 37 — Jobs, CronJobs, DaemonSets and StatefulSets: Choosing the Right Workload

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 8 — Workloads, Multi-Container Pods, Configuration and Health  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0

## What You Practice in This Lesson

1. **Read the Job manifest:** `catalog-job.yaml` uses `apiVersion: batch/v1` and `kind: Job`. `metadata.name` is `catalog-report`, `metadata.namespace` is `pods-lab`, `spec.backoffLimit` is `2`, and `restartPolicy` is `Never`. The container `report` uses image `catalog-api:3.1.0` and prints `catalog report complete`.
2. **Run the Job:** `kubectl apply -f catalog-job.yaml` creates Job `catalog-report`. `kubectl get jobs -n pods-lab` shows completions `1/1`. The Job Pod reaches status `Completed`, and `kubectl logs job/catalog-report -n pods-lab` prints `catalog report complete`.
3. **Read the CronJob:** `catalog-cronjob.yaml` uses `kind: CronJob`, name `catalog-nightly`, schedule `*/5 * * * *`, and `concurrencyPolicy: Forbid`. `kubectl apply -f catalog-cronjob.yaml` creates it. `kubectl create job catalog-nightly-manual --from=cronjob/catalog-nightly -n pods-lab` starts one run without waiting for the clock. That Job completes `1/1` and logs `catalog nightly report complete`.
4. **Run the DaemonSet:** `catalog-daemonset.yaml` uses `kind: DaemonSet` and name `catalog-node-agent`. On this one-node cluster, `kubectl get daemonsets -n pods-lab` shows desired `1`, current `1`, and ready `1`.
5. **Create the StatefulSet:** `catalog-statefulset.yaml` declares headless Service `catalog-state` with `clusterIP: None`, then StatefulSet `catalog-state` with `serviceName: catalog-state` and `replicas: 2`. The Pods are named `catalog-state-0` and `catalog-state-1`.

## Files in This Folder

- `catalog-job.yaml` — the Job manifest
- `catalog-cronjob.yaml` — the CronJob manifest
- `catalog-daemonset.yaml` — the DaemonSet manifest
- `catalog-statefulset.yaml` — the headless Service and StatefulSet manifest
- `Dockerfile` and `app.py` — Catalog API image `catalog-api:3.1.0`
- `Lesson_37_Cheat_Sheet.pdf` — printable reference cheat sheet
