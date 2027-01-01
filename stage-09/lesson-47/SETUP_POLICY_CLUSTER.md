# Policy cluster for Lesson 47

The hub shared documents and this course do not require a specific CNI. The curriculum only pins Cilium v1.20.6 and Calico v3.33.1 as CNI options.

The existing kind cluster fluency uses kindnet. kindnet did not enforce NetworkPolicy on this host: after a default-deny policy, frontend, untrusted and monitor still reached catalog. kindnet logged failures reading /proc/net/netfilter/nfnetlink_queue. The kernel has nftables and BPF, but it does not provide CONFIG_IP_SET, CONFIG_VXLAN, CONFIG_GENEVE, or CONFIG_NETFILTER_XT_TARGET_CT.

Lesson 47 therefore uses a separate kind cluster named policy, so the fluency cluster and the Lesson 46 Gateway setup stay unchanged.

Calico v3.33.1 was tried first, including nftables and BPF modes, and calico-node did not become ready because ipset returned Invalid argument (CONFIG_IP_SET is not set).

Cilium v1.20.6 enforces the policies when it uses native routing on this single-node cluster, with iptables rule installation and the L7 proxy disabled. The default VXLAN tunnel cannot be created because the kernel has no VXLAN device. Cilium also tries to create an ipset, which this kernel rejects, unless iptables rule installation is off.

## Create the cluster

    kind create cluster --name policy --config lab/kind-policy.yaml --kubeconfig /tmp/l47-kubeconfig --wait 0s
    export KUBECONFIG=/tmp/l47-kubeconfig

lab/kind-policy.yaml sets disableDefaultCNI: true and podSubnet: 192.168.0.0/16. The node stays NotReady until Cilium is installed.

The policy node cannot pull from quay.io. Load the pinned images from the host first:

    docker pull quay.io/cilium/cilium:v1.20.6
    docker pull quay.io/cilium/operator-generic:v1.20.6
    docker pull quay.io/cilium/cilium-envoy:v1.39.6-1797429936-be3ad306cce229ce1db92133f22896ce20ebaae8
    kind load docker-image quay.io/cilium/cilium:v1.20.6 --name policy
    kind load docker-image quay.io/cilium/operator-generic:v1.20.6 --name policy
    kind load docker-image quay.io/cilium/cilium-envoy:v1.39.6-1797429936-be3ad306cce229ce1db92133f22896ce20ebaae8 --name policy
    kind load docker-image catalog-api:3.1.0 --name policy
    kubectl apply -f lab/cilium-v1.20.6.yaml
    kubectl -n kube-system rollout status ds/cilium --timeout=180s

lab/cilium-v1.20.6.yaml pins Cilium v1.20.6 and sets native routing, autoDirectNodeRoutes false, Kubernetes IPAM, kube-proxy replacement false, install-iptables-rules false, and enable-l7-proxy false. The operator tolerates node.kubernetes.io/network-unavailable, because that taint is present before the CNI is ready.

Use KUBECONFIG=/tmp/l47-kubeconfig for Lesson 47. Leave fluency on /tmp/l31-kubeconfig.
