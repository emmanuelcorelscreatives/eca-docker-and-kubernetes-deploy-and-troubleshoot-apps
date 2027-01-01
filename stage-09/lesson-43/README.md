# Stage 9, Lesson 43 — Services and ClusterIP: Stable Virtual IPs, Selectors, Endpoints and CoreDNS

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 9 — Services, Gateway API, NetworkPolicies and TLS  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0

## What You Practice in This Lesson

1. **Pod IPs are not stable:** Apply `namespace.yaml`, `catalog-deploy.yaml`, and `catalog-client.yaml`. `kubectl get pods -n services-lab -o wide` shows a different Pod IP for each catalog replica and for the client. A replacement Pod receives a different IP.
2. **ClusterIP Service:** Read `catalog-service.yaml` line by line. `type: ClusterIP` asks for a stable virtual IP. `selector.app: catalog-api` sends traffic to Pods with that label, not to `catalog-client`. Clients use `port: 80`, and the Service forwards to `targetPort: 8080`.
3. **Selector, endpoints and EndpointSlice:** `kubectl describe svc catalog-api -n services-lab` shows the selector, ClusterIP, port 80, targetPort 8080, and the matching endpoints. `kubectl get endpoints` prints a deprecation warning for the v1 Endpoints API. `kubectl get endpointslice` is the current object that lists the Pod IPs behind the Service.
4. **CoreDNS:** From `catalog-client`, call `/health` on the ClusterIP, on the short name `catalog-api`, and on `catalog-api.services-lab.svc.cluster.local`. `nslookup` of the full name returns the ClusterIP from server `10.96.0.10`.
5. **Scale and replace:** Scale the Deployment to 3 replicas. The endpoint list gains the new Pod IP, and the ClusterIP stays the same. Delete one catalog Pod. The deleted Pod IP leaves the endpoint list, the replacement IP appears, and the ClusterIP stays the same.

## Files in This Folder

- `namespace.yaml` — Namespace `services-lab`
- `catalog-deploy.yaml` — Deployment `catalog` with two replicas labeled `app: catalog-api`
- `catalog-client.yaml` — client Pod used to call the Service
- `catalog-service.yaml` — ClusterIP Service `catalog-api`, port 80 to targetPort 8080
- `Dockerfile` and `app.py` — Catalog API image `catalog-api:3.1.0`
- `Lesson_43_Cheat_Sheet.pdf` — printable reference cheat sheet
