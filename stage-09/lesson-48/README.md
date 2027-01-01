# Stage 9, Lesson 48 — TLS for Exposed Apps: cert-manager Certificates on a Gateway HTTPS Listener

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 9 — Services, Gateway API, NetworkPolicies and TLS  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0, cert-manager v1.22.0, Envoy Gateway v1.10.1

## What You Practice in This Lesson

1. **cert-manager:** Install the pinned cert-manager v1.22.0 release on the fluency cluster and enable Gateway API support.
2. **Private CA:** Create a self-signed ClusterIssuer, a CA Certificate, and a CA ClusterIssuer.
3. **Certificate:** Issue catalog-tls for catalog.example.com into a kubernetes.io/tls Secret.
4. **HTTPS listener:** Add an HTTPS listener on port 443 with certificateRefs pointing at catalog-tls.
5. **Proof:** Use curl to confirm HTTPS, inspect the certificate, and follow an HTTPRoute RequestRedirect from HTTP to HTTPS.
6. **Renewal and Secrets:** Observe renewal revision 2, then inspect tls.crt, tls.key, and ca.crt.

## Lab notes

This lesson stays on the fluency cluster and the Lesson 46 Gateway catalog-gateway in routing-lab. The Gateway Programmed condition stays False because no external address is assigned. The listeners still work through the proxy Service.

Gateway API support is not enabled in the default cert-manager manifest. Add the controller argument `--enable-gateway-api`. The controller log then says it is enabling the sig-network Gateway API certificate-shim and HTTP-01 solver. This lesson creates the Certificate directly and references its Secret from the listener.

catalog-client is Alpine and has BusyBox wget, not curl. A wget to the proxy Service DNS name was reset because the HTTPS listener hostname is catalog.example.com, so the client did not send that server name. curl runs on the kind node and sets the name with `--resolve`.

From the kind node, HTTP on ClusterIP port 80 returns 301 with location https://catalog.example.com/. From the host, node port 30669 also returns 301, but the location includes port 30669. Following that location fails because 30669 is the HTTP listener.

## Commands

```bash
kubectl apply -f cert-manager-v1.22.0.yaml
kubectl -n cert-manager patch deploy cert-manager --type json \
  -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--enable-gateway-api"}]'
kubectl apply -f selfsigned-clusterissuer.yaml
kubectl apply -f ca-certificate.yaml
kubectl apply -f ca-clusterissuer.yaml
kubectl apply -f catalog-certificate.yaml
kubectl apply -f catalog-gateway-https.yaml
kubectl apply -f catalog-routing-https.yaml
kubectl apply -f catalog-http-redirect.yaml
```

```bash
kubectl get secret catalog-tls -n routing-lab -o jsonpath='{.data.ca\.crt}' | base64 -d > catalog-ca.crt
docker cp catalog-ca.crt fluency-control-plane:/catalog-ca.crt
docker exec fluency-control-plane curl -sS -D - --cacert /catalog-ca.crt \
  --resolve catalog.example.com:443:10.96.233.136 https://catalog.example.com/
docker exec fluency-control-plane curl -sS -D - -o /dev/null \
  --resolve catalog.example.com:80:10.96.233.136 http://catalog.example.com/
```

The HTTPS request returned HTTP/2 200. The certificate issuer is CN=catalog-lab-ca, and the subject alternative name is catalog.example.com. The HTTP request returned 301 Moved Permanently.
