# Stage 9, Lesson 45 — Ingress, the Ingress NGINX Retirement and Gateway API Basics

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 9 — Services, Gateway API, NetworkPolicies and TLS  
**Tools verified:** kubectl v1.38.0, kindest/node:v1.37.0, Gateway API v1.7.1

## What You Practice in This Lesson

1. **Catalog backend:** Apply `namespace.yaml`, `catalog-deploy.yaml`, `catalog-client.yaml`, and `catalog-service.yaml` in `ingress-lab`. Two catalog replicas run behind the ClusterIP Service `catalog-api`, which forwards port 80 to container port 8080.
2. **Ingress:** Read `catalog-ingress.yaml` line by line. The Ingress matches host `catalog.example.com` and the path prefix `/`, and names `catalog-api` port 80 as its backend. Its address stays empty because no Ingress controller is installed.
3. **Ingress NGINX retirement:** Run `kubectl get ingressclass` and `kubectl get pods -A --selector app.kubernetes.io/name=ingress-nginx`. Ingress NGINX maintenance stopped in March 2026. Existing deployments keep running, but the project no longer receives releases, bug fixes, or security updates. See the [Kubernetes retirement announcement](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/).
4. **Gateway API:** Apply `manifests/gateway-api-v1.7.1-standard.yaml`, then `catalog-gateway.yaml` and `catalog-httproute.yaml`. The Gateway declares an HTTP listener on port 80, and the HTTPRoute attaches to it. Without a Gateway controller, the Gateway reports `Waiting for controller`.

## Commands

```bash
kubectl apply -f namespace.yaml
kubectl apply -f catalog-deploy.yaml
kubectl apply -f catalog-client.yaml
kubectl apply -f catalog-service.yaml
kubectl get pods -n ingress-lab -o wide
kubectl get svc -n ingress-lab -o wide
kubectl apply -f catalog-ingress.yaml
kubectl get ingress -n ingress-lab -o wide
kubectl describe ingress catalog-ingress -n ingress-lab
kubectl get ingressclass
kubectl get pods -A --selector app.kubernetes.io/name=ingress-nginx
kubectl apply -f manifests/gateway-api-v1.7.1-standard.yaml
kubectl get crd | grep gateway
kubectl get crd httproutes.gateway.networking.k8s.io -o jsonpath='{.metadata.annotations.gateway\.networking\.k8s\.io/bundle-version}'; echo
kubectl get gatewayclass
kubectl apply -f catalog-gateway.yaml
kubectl get gateway -n ingress-lab
kubectl apply -f catalog-httproute.yaml
kubectl get httproute -n ingress-lab
kubectl describe gateway catalog-gateway -n ingress-lab
kubectl describe httproute catalog-route -n ingress-lab
```

Remove the lesson namespace with `kubectl delete namespace ingress-lab`. The Gateway API custom resource definitions are cluster-wide, so leave them installed if other lessons use them.

## Files in This Folder

- `namespace.yaml` — Namespace `ingress-lab`
- `catalog-deploy.yaml` — Deployment `catalog` with two replicas labeled `app: catalog-api`
- `catalog-client.yaml` — client Pod `catalog-client`
- `catalog-service.yaml` — ClusterIP Service `catalog-api`, port 80 to targetPort 8080
- `catalog-ingress.yaml` — Ingress `catalog-ingress`
- `catalog-gateway.yaml` — Gateway `catalog-gateway`
- `catalog-httproute.yaml` — HTTPRoute `catalog-route`
- `manifests/gateway-api-v1.7.1-standard.yaml` — Gateway API v1.7.1 standard installation manifest from https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.1/standard-install.yaml
- `Dockerfile` and `app.py` — Catalog API image `catalog-api:3.1.0`
- `Lesson_45_Cheat_Sheet.pdf` — printable reference cheat sheet
