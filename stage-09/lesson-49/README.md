# Stage 9, Lesson 49 — Milestone 5: Expose Catalog Through a TLS Gateway with NetworkPolicies

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 9 — Services, Gateway API, NetworkPolicies and TLS  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0, Cilium v1.20.6, Gateway API v1.7.1, Envoy Gateway v1.10.1, cert-manager v1.22.0

## What You Practice in This Lesson

1. **Enforcing cluster:** Use the Lesson 47 `policy` cluster with Cilium native routing, because kindnet on fluency did not enforce NetworkPolicy.
2. **TLS Gateway:** Bring together the catalog Deployment and Service, the HTTPS listener with the cert-manager certificate, and the HTTP-to-HTTPS redirect.
3. **NetworkPolicies:** Deny all ingress and egress in `routing-lab`, then allow DNS and ingress from the Gateway proxy.
4. **Proof:** Confirm HTTPS through the Gateway, blocked direct access from an untrusted Pod, and the HTTP redirect.

## Setup

From the repository root, create the policy cluster as described in [Lesson 47](../lesson-47/SETUP_POLICY_CLUSTER.md), or reuse an existing one.

```bash
export KUBECONFIG=/tmp/l47-kubeconfig
```

The recorded host needed kube-proxy in nftables mode. Edit the `kube-proxy` ConfigMap in `kube-system`, set `mode: nftables` under `data.config.conf`, and restart the DaemonSet:

```bash
kubectl -n kube-system edit cm kube-proxy
kubectl -n kube-system rollout restart ds/kube-proxy
kubectl -n kube-system rollout status ds/kube-proxy
```

Install the Gateway controller, catalog, and certificates:

```bash
kubectl apply --server-side -f stage-09/lesson-46/manifests/gateway-api-v1.7.1-standard.yaml
kubectl apply --server-side -f stage-09/lesson-46/controller/envoy-gateway-v1.10.1-no-crds.yaml
kubectl -n envoy-gateway-system rollout status deployment/envoy-gateway
kubectl apply -f stage-09/lesson-49/gatewayclass.yaml
kubectl apply -f stage-09/lesson-49/namespace.yaml
kubectl apply -f stage-09/lesson-49/catalog-deploy.yaml -f stage-09/lesson-49/catalog-canary-deploy.yaml -f stage-09/lesson-49/catalog-client.yaml -f stage-09/lesson-49/catalog-service.yaml -f stage-09/lesson-49/catalog-canary-service.yaml -f stage-09/lesson-49/untrusted.yaml

kubectl apply --server-side -f stage-09/lesson-48/cert-manager-v1.22.0.yaml
kubectl -n cert-manager patch deploy cert-manager --type json \
  -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--enable-gateway-api"}]'
kubectl -n cert-manager rollout status deployment/cert-manager
kubectl -n cert-manager rollout status deployment/cert-manager-webhook
```

Load the catalog images into the policy cluster before deploying:

```bash
kind load docker-image catalog-api:3.1.0 catalog-api:3.2.0 --name policy
```

Then create the certificates and routes:

```bash
kubectl apply -f stage-09/lesson-49/selfsigned-clusterissuer.yaml
kubectl apply -f stage-09/lesson-49/ca-certificate.yaml
kubectl -n cert-manager wait --for=condition=Ready certificate/catalog-ca --timeout=120s
kubectl apply -f stage-09/lesson-49/ca-clusterissuer.yaml
kubectl wait --for=condition=Ready clusterissuer/catalog-ca --timeout=120s
kubectl apply -f stage-09/lesson-49/catalog-certificate.yaml
kubectl -n routing-lab wait --for=condition=Ready certificate/catalog-tls --timeout=120s
kubectl apply -f stage-09/lesson-49/catalog-gateway-https.yaml -f stage-09/lesson-49/catalog-routing-https.yaml -f stage-09/lesson-49/catalog-http-redirect.yaml
```

## Apply the policies and verify

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 49 cheat sheet](Lesson_49_Cheat_Sheet.pdf).

| Check | Observed result |
|---|---|
| HTTPS through the Gateway | HTTP/2 200; issuer CN=catalog-lab-ca; SAN catalog.example.com |
| DNS from untrusted Pod | Resolved catalog-api |
| Direct Service and Pod access from untrusted Pod | Timed out |
| HTTP through the Gateway | 301 to https://catalog.example.com/; following it returned HTTP/2 200 |

The catalog Service listens on port 80. Test the Service on port 80 and test a Pod directly on port 8080, so a connection to the wrong port is not mistaken for policy enforcement.
