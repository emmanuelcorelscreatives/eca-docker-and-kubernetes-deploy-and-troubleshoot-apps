# Stage 8, Lesson 39 — Secrets: Creating, Mounting and Protecting Sensitive Data in Kubernetes

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 8 — Workloads, Multi-Container Pods, Configuration and Health  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0

## What You Practice in This Lesson

1. **Read the Secret manifest:** `catalog-secret.yaml` uses `apiVersion: v1` and `kind: Secret`. `metadata.name` is `catalog-secret`, and `metadata.namespace` is `pods-lab`. `type: Opaque` is the generic Secret type. `stringData` holds `DB_USER: catalog_app` and `DB_PASSWORD: training-pass-39` as plain text in the manifest.
2. **Create the Secret and decode it:** `kubectl apply -f catalog-secret.yaml` replies `secret/catalog-secret created`. `kubectl get secrets -n pods-lab` shows `catalog-secret` with type `Opaque` and `DATA 2`. The stored `data` values are base64, which is encoding, not encryption. `kubectl describe secret catalog-secret -n pods-lab` hides the values and shows `16 bytes` for `DB_PASSWORD` and `11 bytes` for `DB_USER`. Decoding returns `catalog_app` and `training-pass-39`.
3. **Load the keys as environment variables:** `catalog-secret-env.yaml` uses `envFrom` with `secretRef` name `catalog-secret`. `printenv DB_USER` prints `catalog_app`, and `printenv DB_PASSWORD` prints `training-pass-39`.
4. **Mount the same keys as files:** `catalog-secret-file.yaml` mounts Secret `catalog-secret` at `/etc/catalog-secret` read only. Each key appears as a file. `cat /etc/catalog-secret/DB_USER` prints `catalog_app`, and `cat /etc/catalog-secret/DB_PASSWORD` prints `training-pass-39`. `printenv DB_PASSWORD` in this Pod prints nothing and exits with code 1.
5. **Compare the Pods:** describe shows `Environment Variables from: catalog-secret Secret Optional: false` on the environment Pod, and `/etc/catalog-secret from catalog-secret (ro)` on the file Pod. Both Pods are `Running`.

## Files in This Folder

- `catalog-secret.yaml` — the Secret manifest
- `catalog-secret-env.yaml` — the Pod that reads the Secret as environment variables
- `catalog-secret-file.yaml` — the Pod that mounts the Secret as files
- `Dockerfile` and `app.py` — Catalog API image `catalog-api:3.1.0`
- `Lesson_39_Cheat_Sheet.pdf` — printable reference cheat sheet
