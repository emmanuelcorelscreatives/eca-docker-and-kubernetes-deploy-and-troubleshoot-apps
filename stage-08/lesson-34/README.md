# Stage 8, Lesson 34 — Pods Explained: YAML Manifests, kubectl apply, describe and the Pod Lifecycle

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 8 — Workloads, Multi-Container Pods, Configuration and Health  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0

## What You Practice in This Lesson

1. **Read the Pod manifest:** `catalog-pod.yaml` declares `apiVersion: v1`, `kind: Pod`, `metadata.name: catalog-pod`, `metadata.namespace: pods-lab`, label `app: catalog-api`, container `catalog-api`, image `catalog-api:3.1.0`, `imagePullPolicy: IfNotPresent`, and `containerPort: 8080`.
2. **Apply it:** `kubectl apply -f catalog-pod.yaml` sends the manifest to the API server. The reply is `pod/catalog-pod created` when the Pod did not exist yet.
3. **Watch it start:** `kubectl get pods -n pods-lab -o wide` shows `catalog-pod` ready `1/1`, status `Running`, restarts `0`, IP `10.244.0.30`, on node `fluency-control-plane`.
4. **Describe it:** `kubectl describe pod catalog-pod -n pods-lab` shows QoS class `BestEffort` and the events Scheduled, Pulled, Created and Started.
5. **Read the stored object:** `kubectl get pod catalog-pod -n pods-lab -o yaml` shows fields Kubernetes added, including `restartPolicy: Always`, and `status.phase: Running`.

## Files in This Folder

- `catalog-pod.yaml` — the Pod manifest used in the lesson
- `Dockerfile` and `app.py` — Catalog API image `catalog-api:3.1.0`
- `Lesson_34_Cheat_Sheet.pdf` — printable reference cheat sheet
