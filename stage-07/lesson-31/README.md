# Stage 7, Lesson 31 — kubectl Fluency, Namespaces, Labels, API Resources and the Headlamp UI

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Tools verified:** `kubectl v1.38.0`, `kind v0.33.0`, `kindest/node:v1.37.0`, `Headlamp v0.47.0`

## What You Practice in This Lesson

1. **Contexts & API discovery:** `kubectl config get-contexts`, `kubectl config current-context`, `kubectl api-resources`, `kubectl get nodes -o wide`, `kubectl get pods`.
2. **Output formats & inline docs:** `-o wide`, `kubectl describe`, `kubectl explain`, `-o yaml`, `-o jsonpath`, and `-o custom-columns`.
3. **Namespaces:** create `catalog-dev`, store it as the default namespace on the active context, and compare default queries against `-n default` and `--all-namespaces`.
4. **Labels, selectors & annotations:** label Deployments and Pods, filter with `-l` and `--show-labels`, and store metadata with `kubectl annotate`.
5. **Safe live mutations:** `kubectl patch --type=merge`, `kubectl edit`, `kubectl diff`, and `kubectl apply --dry-run=server`.
6. **Headlamp v0.47.0 (Official Kubernetes SIG UI):** pin the official in-cluster manifest to `ghcr.io/headlamp-k8s/headlamp:v0.47.0`, load the image into kind, create `headlamp-admin` ServiceAccount + `cluster-admin` binding, generate a fresh token with `kubectl create token`, port-forward `18081:80`, and browse the same Pods and Namespaces in the browser.

## Files in This Folder

- `Dockerfile` and `app.py` — Catalog API (`catalog-api:3.1.0`)
- `catalog-deployment.yaml` — 2-replica Deployment + NodePort Service (port 30080)
- `catalog-deploy-only.yaml` — Deployment-only manifest used for `kubectl diff` and `--dry-run=server`
- `headlamp-v0.47.0.yaml` — Pinned official Headlamp `v0.47.0` manifest (`imagePullPolicy: Never` for preloaded kind images)
- `Lesson_31_Cheat_Sheet.pdf` — Printable 1-page reference cheat sheet
