# Stage 9, Lesson 46 — Gateway API Routing: Paths, Hostnames, Header Rules and Traffic Splitting

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 9 — Services, Gateway API, NetworkPolicies and TLS  
**Tools verified:** kubectl v1.38.0, kindest/node:v1.37.0, Gateway API v1.7.1, Envoy Gateway v1.10.1

## What You Practice in This Lesson

1. **Stable and canary backends:** Deploy two stable `catalog` replicas, which return version 3.1.0, and one `catalog-canary` replica, which returns version 3.2.0. Each Deployment has its own ClusterIP Service.
2. **Gateway:** Attach `catalog-gateway` to the `eg` GatewayClass implemented by Envoy Gateway.
3. **Path routing:** Send an exact `/health` request and the default `/` to the stable catalog. Send `/canary` to the canary and rewrite that prefix to `/`.
4. **Hostname and header routing:** Send `canary.example.com` to the canary, then send requests carrying `x-catalog-version: canary` to the canary.
5. **Traffic splitting:** Divide requests between the stable and canary Services with weights 80 and 20.

## Controller Setup

Install Gateway API first. The Envoy Gateway v1.10.1 installation manifest included here has its own bundled Gateway API CRDs removed, so installing it does not replace Gateway API v1.7.1.

```bash
docker build -t catalog-api:3.1.0 --build-arg APP_VERSION=3.1.0 .
docker build -t catalog-api:3.2.0 --build-arg APP_VERSION=3.2.0 .
kind load docker-image catalog-api:3.1.0 catalog-api:3.2.0 --name <kind-cluster-name>
kubectl apply -f manifests/gateway-api-v1.7.1-standard.yaml
kubectl apply -f controller/envoy-gateway-v1.10.1-no-crds.yaml
kubectl rollout status deployment/envoy-gateway -n envoy-gateway-system
kubectl apply -f gatewayclass.yaml
kubectl get gatewayclass
```

## Deploy the Backends and Gateway

```bash
kubectl apply -f namespace.yaml
kubectl apply -f catalog-deploy.yaml
kubectl apply -f catalog-canary-deploy.yaml
kubectl apply -f catalog-client.yaml
kubectl apply -f catalog-service.yaml
kubectl apply -f catalog-canary-service.yaml
kubectl get pods -n routing-lab -o wide
kubectl get svc -n routing-lab -o wide
kubectl get pods -n envoy-gateway-system
kubectl apply -f catalog-gateway.yaml
kubectl get gateway -n routing-lab
kubectl describe gateway catalog-gateway -n routing-lab
kubectl get svc -n envoy-gateway-system
```

In the lesson's kind cluster, the Gateway was Accepted, but its address was empty and Programmed was False with reason `AddressNotAssigned`, because no external address was assigned. The listener was Programmed, and requests from inside the cluster still reached the proxy.

## Route by Path

```bash
kubectl apply -f path-route.yaml
kubectl get httproute -n routing-lab
GW=$(kubectl get svc -n envoy-gateway-system -o name | grep '^service/envoy-routing-lab-catalog-gateway-' | sed 's|service/||').envoy-gateway-system.svc.cluster.local
kubectl exec -n routing-lab catalog-client -- wget -qO- --header='Host: catalog.example.com' http://$GW/health; echo
kubectl exec -n routing-lab catalog-client -- wget -qO- --header='Host: catalog.example.com' http://$GW/; echo
kubectl exec -n routing-lab catalog-client -- wget -qO- --header='Host: catalog.example.com' http://$GW/canary; echo
kubectl exec -n routing-lab catalog-client -- wget -qO- --header='Host: catalog.example.com' http://$GW/canary/health; echo
kubectl exec -n routing-lab catalog-client -- wget -S -O- --header='Host: other.example.com' http://$GW/ 2>&1 | head -8
```

| Request | Observed result |
|---|---|
| `/health` or `/`, Host `catalog.example.com` | 3.1.0 |
| `/canary` or `/canary/health`, Host `catalog.example.com` | 3.2.0 |
| `/`, Host `other.example.com` | HTTP 404 |

## Route by Hostname and Header

```bash
kubectl apply -f host-route.yaml
kubectl exec -n routing-lab catalog-client -- wget -qO- --header='Host: canary.example.com' http://$GW/; echo
# 3.2.0
kubectl exec -n routing-lab catalog-client -- wget -qO- --header='Host: catalog.example.com' http://$GW/; echo
# 3.1.0

kubectl delete httproute path-route -n routing-lab
kubectl apply -f header-route.yaml
kubectl exec -n routing-lab catalog-client -- wget -qO- --header='Host: catalog.example.com' --header='x-catalog-version: canary' http://$GW/; echo
# 3.2.0
kubectl exec -n routing-lab catalog-client -- wget -qO- --header='Host: catalog.example.com' http://$GW/; echo
# 3.1.0
kubectl exec -n routing-lab catalog-client -- wget -qO- --header='Host: catalog.example.com' --header='x-catalog-version: stable' http://$GW/; echo
# 3.1.0
```

## Split Traffic by Weight

```bash
kubectl apply -f split-route.yaml
for i in $(seq 1 40); do kubectl exec -n routing-lab catalog-client -- wget -qO- --header='Host: catalog.example.com' http://$GW/; echo; done | python3 -c 'import sys,json,collections; c=collections.Counter(json.loads(l)["version"] for l in sys.stdin if l.strip()); print(dict(c))'
# {'3.2.0': 8, '3.1.0': 32}
kubectl get httproute -n routing-lab
```

`split-route.yaml` and `header-route.yaml` use the same HTTPRoute name, `catalog-routing`, so applying the split replaces the header rules. Weights are relative, and a small sample can differ from the configured shares. A request header is not a security boundary.

Remove the lesson namespace with `kubectl delete namespace routing-lab`. Leave the cluster-wide Gateway API definitions and the Envoy Gateway controller installed if other lessons use them.

## Files in This Folder

- `namespace.yaml` — Namespace `routing-lab`
- `catalog-deploy.yaml`, `catalog-canary-deploy.yaml` — stable and canary Deployments
- `catalog-service.yaml`, `catalog-canary-service.yaml` — ClusterIP Services for the two backends
- `catalog-client.yaml` — client Pod `catalog-client`
- `gatewayclass.yaml` — GatewayClass `eg`
- `catalog-gateway.yaml` — Gateway `catalog-gateway`, HTTP listener on port 80
- `path-route.yaml`, `host-route.yaml`, `header-route.yaml`, `split-route.yaml` — HTTPRoutes
- `manifests/gateway-api-v1.7.1-standard.yaml` — Gateway API v1.7.1 standard CRDs
- `controller/envoy-gateway-v1.10.1-no-crds.yaml` — Envoy Gateway v1.10.1 without bundled CRDs
- `Dockerfile` and `app.py` — Catalog API image
- `Lesson_46_Cheat_Sheet.pdf` — printable reference cheat sheet
