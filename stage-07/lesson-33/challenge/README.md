# Stage 7 Finale Challenge: Diagnose kubeconfig, Context, Namespace and kubectl Errors

Use the fluency kind cluster and the kubeconfig from this stage. Do not recreate the cluster to make an error disappear. Read the error text first, then check the kubeconfig, the current context, and the namespace.

1. Print KUBECONFIG, kubectl config get-contexts, and kubectl config current-context. Write down the current context and its default namespace.
2. Run kubectl config view --minify and write down the server address.
3. Point KUBECONFIG at a file that does not exist and run kubectl get pods. Record the host and port in the refusal, and explain why that address is not the fluency API.
4. Restore the real kubeconfig. Run kubectl config use-context kind-missing. Record the error and confirm the current context did not change.
5. Compare kubectl get pods with kubectl get pods -n troubleshoot. Record the Pod names in each namespace.
6. Run kubectl get pods -n troubleshoot-lab. Record the message and the exit code, then use kubectl get namespaces to decide whether that namespace exists.
7. Run kubectl get podss and kubectl get pod catalog-api -n troubleshoot. Explain which error is a resource-type spelling and which error is a missing object name.
8. Confirm the real Pod names with kubectl get pods -n troubleshoot, and confirm the Deployment name with kubectl get deployment catalog-api -n troubleshoot.

See solution/ only after attempting the challenge.
