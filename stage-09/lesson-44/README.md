# Stage 9, Lesson 44 — NodePort, LoadBalancer and Port Forwarding: Reaching Services from Outside

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 9 — Services, Gateway API, NetworkPolicies and TLS  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0

## What You Practice in This Lesson

1. **ClusterIP stays internal:** Apply `namespace.yaml`, `catalog-deploy.yaml`, `catalog-client.yaml`, and `catalog-service.yaml` in `expose-lab`. The client Pod reaches `catalog-api`. A curl from this machine to the ClusterIP `10.96.49.160` times out.
2. **NodePort:** Read `catalog-nodeport.yaml` line by line. `type: NodePort` opens node port `30084`. `port: 80` is the Service port, and `targetPort: 8080` is the Pod port. `curl http://172.24.0.2:30084/health` returns the health JSON. Port 80 on the node does not reach this Service.
3. **LoadBalancer:** Read `catalog-lb.yaml`. `type: LoadBalancer` asks for an external address. On this lab cluster the EXTERNAL-IP stays `<pending>`, and Kubernetes allocates node port `31110`. `curl http://172.24.0.2:31110/health` returns the health JSON.
4. **Port forwarding:** `kubectl port-forward -n expose-lab svc/catalog-api 8080:80` maps localhost port 8080 to Service port 80. Local curl works while the tunnel runs, and it is refused after the tunnel stops. `catalog-api` stays type ClusterIP.

## Files in This Folder

- `namespace.yaml` — Namespace `expose-lab`
- `catalog-deploy.yaml` — Deployment `catalog` with two replicas labeled `app: catalog-api`
- `catalog-client.yaml` — client Pod used to call the Service from inside the cluster
- `catalog-service.yaml` — ClusterIP Service `catalog-api`, port 80 to targetPort 8080
- `catalog-nodeport.yaml` — NodePort Service `catalog-nodeport`, nodePort 30084
- `catalog-lb.yaml` — LoadBalancer Service `catalog-lb`
- `Dockerfile` and `app.py` — Catalog API image `catalog-api:3.1.0`
- `Lesson_44_Cheat_Sheet.pdf` — printable reference cheat sheet
