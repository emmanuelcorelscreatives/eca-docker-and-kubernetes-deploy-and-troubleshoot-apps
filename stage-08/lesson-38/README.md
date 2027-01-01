# Stage 8, Lesson 38 — ConfigMaps: Externalize Configuration as Environment Variables and Files

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 8 — Workloads, Multi-Container Pods, Configuration and Health  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0

## What You Practice in This Lesson

1. **Read the ConfigMap manifest:** `catalog-configmap.yaml` uses `apiVersion: v1` and `kind: ConfigMap`. `metadata.name` is `catalog-config`, and `metadata.namespace` is `pods-lab`. The data keys are `APP_VERSION: "3.8.0"`, `CATALOG_MODE: training`, and the literal block `catalog.properties`.
2. **Create the ConfigMap:** `kubectl apply -f catalog-configmap.yaml` replies `configmap/catalog-config created`. `kubectl get configmaps -n pods-lab` shows `catalog-config` with `DATA 3`.
3. **Load the keys as environment variables:** `catalog-config-env.yaml` uses `envFrom` with `configMapRef` name `catalog-config`. `printenv APP_VERSION` prints `3.8.0`, and the health response reports version `3.8.0`.
4. **Mount the same keys as files:** `catalog-config-file.yaml` mounts ConfigMap `catalog-config` at `/etc/catalog` read only. Each key appears as a file. `cat /etc/catalog/catalog.properties` prints `service=catalog-api`, `mode=training`, and `version=3.8.0`. `printenv APP_VERSION` in this Pod prints the image default `3.0.0`.
5. **Compare the Pods:** describe shows `Environment Variables from: catalog-config ConfigMap Optional: false` on the environment Pod, and `/etc/catalog from catalog-config (ro)` on the file Pod. Both Pods are `Running`.

## Files in This Folder

- `catalog-configmap.yaml` — the ConfigMap manifest
- `catalog-config-env.yaml` — the Pod that reads the ConfigMap as environment variables
- `catalog-config-file.yaml` — the Pod that mounts the ConfigMap as files
- `Dockerfile` and `app.py` — Catalog API image `catalog-api:3.1.0`
- `Lesson_38_Cheat_Sheet.pdf` — printable reference cheat sheet
