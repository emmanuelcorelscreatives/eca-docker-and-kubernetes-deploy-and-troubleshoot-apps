# Stage 7, Lesson 33 — Troubleshooting Drill: kubeconfig, Contexts, Wrong Namespace and kubectl Errors

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 7 finale  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0

## What You Practice in This Lesson

1. **Read the active kubeconfig:** KUBECONFIG is /tmp/l31-kubeconfig. The current context is kind-fluency, and that context's default namespace is catalog-dev. The API server is https://127.0.0.1:37159.
2. **Missing kubeconfig:** pointing KUBECONFIG at /tmp/l33-missing-kubeconfig makes kubectl fall back to localhost:8080 and print "The connection to the server localhost:8080 was refused".
3. **Missing context:** kubectl config use-context kind-missing prints 'error: no context exists with the name: "kind-missing"'. The current context stays kind-fluency.
4. **Wrong namespace:** kubectl get pods lists catalog-api-74c4ffcfcd-g7z9p and catalog-api-74c4ffcfcd-trcnt in catalog-dev. kubectl get pods -n troubleshoot lists catalog-api-74c4ffcfcd-8rrr4 and catalog-api-74c4ffcfcd-s5q4r. kubectl get pods -n troubleshoot-lab prints "No resources found in troubleshoot-lab namespace." and exits 0. kubectl get namespaces shows troubleshoot and does not show troubleshoot-lab.
5. **kubectl errors:** kubectl get podss prints 'error: the server doesn't have a resource type "podss"'. kubectl get pod catalog-api -n troubleshoot prints 'Error from server (NotFound): pods "catalog-api" not found'. The Deployment itself is named catalog-api.

## Files in This Folder

- Dockerfile and app.py — Catalog API (catalog-api:3.1.0)
- catalog-deploy-only.yaml — healthy 2-replica Deployment, image catalog-api:3.1.0
- Lesson_33_Cheat_Sheet.pdf — printable reference cheat sheet
- challenge/ — Stage 7 finale drill
- solution/ — worked answers for the drill
