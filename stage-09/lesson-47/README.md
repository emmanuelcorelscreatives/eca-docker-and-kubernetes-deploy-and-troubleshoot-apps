# Stage 9, Lesson 47 — NetworkPolicies: Default Deny, Allow Rules and Testing Pod-to-Pod Traffic

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 9 — Services, Gateway API, NetworkPolicies and TLS  
**Tools verified:** kubectl v1.38.0, kind v0.33.0, kindest/node:v1.37.0, Cilium v1.20.6

## What You Practice in This Lesson

1. **Policy cluster:** Create a separate kind cluster named policy with the default CNI disabled, and install Cilium v1.20.6 so NetworkPolicies are enforced.
2. **Baseline:** Deploy catalog, frontend and untrusted in policy-lab, and monitor in policy-monitor. Before any policy, all three clients reach catalog.
3. **Default deny:** Deny ingress and egress for every Pod in policy-lab. The clients time out, and DNS fails.
4. **Allow rules:** Allow DNS, then allow frontend ingress and egress to catalog, then allow the monitor Pod from policy-monitor.
5. **Both directions:** Removing the frontend egress rule blocks frontend again, while monitor stays allowed.

## Why a Separate Cluster

The hub and this course do not require one CNI. The curriculum pins Cilium v1.20.6 and Calico v3.33.1 as options.

The earlier kind cluster fluency uses kindnet. On this host, kindnet accepted a default-deny NetworkPolicy, but frontend, untrusted and monitor still reached catalog. kindnet logged failures reading /proc/net/netfilter/nfnetlink_queue. The kernel has BPF and nftables, but it does not provide CONFIG_IP_SET, CONFIG_VXLAN, CONFIG_GENEVE, or CONFIG_NETFILTER_XT_TARGET_CT.

Calico v3.33.1 was tried first, including nftables and BPF modes. calico-node did not become ready because ipset returned Invalid argument.

Cilium v1.20.6 enforces the policies on a single-node cluster with native routing. The default VXLAN tunnel cannot be created because the kernel has no VXLAN device. Cilium also tries to create an ipset unless iptables rule installation is disabled. The policy cluster leaves fluency and the Lesson 46 Gateway setup unchanged.

## Create the Policy Cluster

```bash
kind create cluster --name policy --config kind-policy.yaml --kubeconfig /tmp/l47-kubeconfig --wait 0s
export KUBECONFIG=/tmp/l47-kubeconfig
kubectl get nodes
# policy-control-plane   NotReady
```

kind-policy.yaml sets disableDefaultCNI: true and podSubnet: 192.168.0.0/16.

The policy node cannot pull from quay.io. Load the pinned images from the host:

```bash
docker pull quay.io/cilium/cilium:v1.20.6
docker pull quay.io/cilium/operator-generic:v1.20.6
docker pull quay.io/cilium/cilium-envoy:v1.39.6-1797429936-be3ad306cce229ce1db92133f22896ce20ebaae8
kind load docker-image quay.io/cilium/cilium:v1.20.6 --name policy
kind load docker-image quay.io/cilium/operator-generic:v1.20.6 --name policy
kind load docker-image quay.io/cilium/cilium-envoy:v1.39.6-1797429936-be3ad306cce229ce1db92133f22896ce20ebaae8 --name policy
kind load docker-image catalog-api:3.1.0 --name policy
kubectl apply -f cilium-v1.20.6.yaml
kubectl -n kube-system rollout status ds/cilium --timeout=180s
kubectl get nodes
# policy-control-plane   Ready
```

cilium-v1.20.6.yaml uses native routing, autoDirectNodeRoutes false, Kubernetes IPAM, kube-proxy replacement false, install-iptables-rules false, and enable-l7-proxy false. The operator tolerates node.kubernetes.io/network-unavailable.

## Deploy and Test

```bash
kubectl apply -f namespaces.yaml
kubectl apply -f workloads.yaml
kubectl exec -n policy-lab frontend -- wget -T 3 -O - http://catalog-api.policy-lab.svc.cluster.local/health
# status ok, version 3.1.0

kubectl apply -f default-deny.yaml
# frontend, untrusted and monitor time out; DNS lookup fails

kubectl apply -f allow-dns.yaml
# DNS resolves catalog-api, HTTP is still denied

kubectl apply -f allow-frontend.yaml
# frontend still times out, because frontend egress is still denied

kubectl apply -f allow-frontend-egress.yaml
# frontend receives status ok, version 3.1.0

kubectl apply -f allow-monitor.yaml
# monitor receives status ok, version 3.1.0

kubectl delete networkpolicy allow-frontend-egress -n policy-lab
# frontend times out again; monitor still receives status ok
```

## Files in This Folder

- kind-policy.yaml — kind cluster policy with the default CNI disabled
- cilium-v1.20.6.yaml — Cilium v1.20.6 native-routing manifest for this kernel
- SETUP_POLICY_CLUSTER.md — setup notes for the policy cluster
- namespaces.yaml — policy-lab and policy-monitor
- workloads.yaml — catalog, frontend, untrusted, monitor, and Service catalog-api
- default-deny.yaml, allow-dns.yaml, allow-frontend.yaml, allow-frontend-egress.yaml, allow-monitor.yaml
- Dockerfile and app.py — catalog API image
- Lesson_47_Cheat_Sheet.pdf — printable reference cheat sheet
