# Stage 9, Lesson 50 — Troubleshooting Drill: Service, DNS, Gateway, TLS and NetworkPolicy Failures

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 9 finale — Services, Gateway API, NetworkPolicies and TLS  
**Tools verified:** kubectl, kind cluster `policy`, Cilium v1.20.6, Gateway API v1.7.1, Envoy Gateway v1.10.1, cert-manager v1.22.0

## What You Practice in This Lesson

1. **Baseline:** Confirm HTTPS through the Gateway, DNS from the untrusted Pod, and the expected direct-Pod timeout.
2. **Service selector:** A selector that matches no Pod leaves the EndpointSlice empty. HTTPS returns 503, except when the 80/20 split sends the request to the canary.
3. **DNS policy:** An allow-dns destination selector that misses CoreDNS makes nslookup time out, while HTTPS by address still returns 200.
4. **HTTPRoute sectionName:** A parent section that matches no listener returns HTTP/2 404, with Accepted=False and NoMatchingParent.
5. **TLS Secret reference:** A listener certificate reference to a missing Secret refuses connections on port 443. The Certificate can still be Ready.
6. **NetworkPolicy source:** An allow-gateway namespace selector that misses envoy-gateway-system makes HTTPS time out, while the HTTP redirect still returns 301.

Apply one fault, show the symptom, diagnose it, restore the original manifest, and confirm the baseline before the next fault.

## Setup

Reuse the Lesson 49 policy cluster.

```bash
export KUBECONFIG=/tmp/l47-kubeconfig
```

The fault manifests are in [faults/](faults/). The Stage 9 finale challenge is in [challenge/](challenge/), with the solution in [solution/](solution/).

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 50 cheat sheet](Lesson_50_Cheat_Sheet.pdf).

| Fault | Observed symptom | Diagnosis |
|---|---|---|
| Service selector app=catalog-missing | HTTPS 503; a canary response can still be 200 | Endpoints none; EndpointSlice empty; Pods Running with app=catalog-api |
| allow-dns selects kube-dns-missing | nslookup times out; HTTPS by address still 200 | CoreDNS Running with k8s-app=kube-dns |
| HTTPRoute sectionName https-missing | HTTP/2 404 | Accepted=False, NoMatchingParent |
| Listener Secret catalog-tls-missing | Connection refused on 443 | ResolvedRefs=False, InvalidCertificateRef; Certificate catalog-tls Ready |
| allow-gateway namespace envoy-missing | HTTPS times out; redirect still 301 | Namespace selector does not match envoy-gateway-system; Envoy response flags DR |

The catalog Service port is 80. The container port is 8080.
