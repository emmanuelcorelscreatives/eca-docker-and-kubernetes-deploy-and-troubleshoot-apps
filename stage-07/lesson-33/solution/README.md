# Stage 7 Finale Solution: kubeconfig, Context, Namespace and kubectl Errors

1. echo of KUBECONFIG prints /tmp/l31-kubeconfig. kubectl config current-context prints kind-fluency. The NAMESPACE column on kubectl config get-contexts is catalog-dev.
2. kubectl config view --minify shows server: https://127.0.0.1:37159.
3. KUBECONFIG=/tmp/l33-missing-kubeconfig kubectl get pods prints "The connection to the server localhost:8080 was refused". localhost:8080 is kubectl's fallback when it cannot read a kubeconfig. The fluency API is 127.0.0.1:37159.
4. Restore KUBECONFIG=/tmp/l31-kubeconfig. kubectl config use-context kind-missing prints 'error: no context exists with the name: "kind-missing"'. kubectl config get-contexts still marks kind-fluency as current.
5. Default kubectl get pods lists catalog-api-74c4ffcfcd-g7z9p and catalog-api-74c4ffcfcd-trcnt. kubectl get pods -n troubleshoot lists catalog-api-74c4ffcfcd-8rrr4 and catalog-api-74c4ffcfcd-s5q4r.
6. kubectl get pods -n troubleshoot-lab prints "No resources found in troubleshoot-lab namespace." and exits 0. kubectl get namespaces includes troubleshoot and does not include troubleshoot-lab.
7. kubectl get podss prints 'error: the server doesn't have a resource type "podss"'. That is a resource-type spelling. kubectl get pod catalog-api -n troubleshoot prints 'Error from server (NotFound): pods "catalog-api" not found'. The resource type is valid; the object name is not a Pod name.
8. kubectl get pods -n troubleshoot shows catalog-api-74c4ffcfcd-8rrr4 and catalog-api-74c4ffcfcd-s5q4r. kubectl get deployment catalog-api -n troubleshoot succeeds because the Deployment is named catalog-api.
