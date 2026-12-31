# Stage 8, Lesson 35 — Multi-Container Pods: Init Containers, Sidecars and Shared Volumes

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 8 — Workloads, Multi-Container Pods, Configuration and Health  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0

## What You Practice in This Lesson

1. **Read the multi-container manifest:** `catalog-multi.yaml` declares an `emptyDir` named `shared-data`, an init container `prepare-catalog`, a sidecar `log-sidecar` with `restartPolicy: Always`, and the application container `catalog-api`. All three mount `shared-data` at `/data`.
2. **Apply it:** `kubectl apply -f catalog-multi.yaml` sends the manifest to the API server. When the same manifest is already applied, the reply is `pod/catalog-multi configured`.
3. **Read the Ready count:** `kubectl get pods -n pods-lab -o wide` shows `catalog-multi` ready `2/2`, status `Running`, restarts `0`, IP `10.244.0.33`, on node `fluency-control-plane`. Ready `2/2` counts `catalog-api` and `log-sidecar`.
4. **Describe it:** `kubectl describe pod catalog-multi -n pods-lab` shows `prepare-catalog` Terminated with reason Completed, `log-sidecar` Running under Init Containers, and `shared-data` as an EmptyDir.
5. **Read the shared volume:** `kubectl exec catalog-multi -n pods-lab -c catalog-api -- cat /data/init.txt` prints `prepared-by-init`. The same exec on `/data/status.txt` prints `catalog-ready`, and on `/data/sidecar.log` prints UTC timestamps written by the sidecar.

## Files in This Folder

- `catalog-multi.yaml` — the multi-container Pod manifest used in the lesson
- `Dockerfile` and `app.py` — Catalog API image `catalog-api:3.1.0`
- `Lesson_35_Cheat_Sheet.pdf` — printable reference cheat sheet
