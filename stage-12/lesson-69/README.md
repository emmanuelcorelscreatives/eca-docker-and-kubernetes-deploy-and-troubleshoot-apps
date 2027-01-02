# Stage 12, Lesson 69 — Join Worker Nodes, Manage kubeadm Certificates and Reset a Node Safely

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 12 — Cluster Installation, Lifecycle and Extension Interfaces (Lessons 67–74)

This lesson verifies worker join prerequisites, joins a spare worker to the kubeadm cluster built in Lesson 68, proves pod DNS and service networking from the new worker, inspects kubeadm certificate expiration, and cordons, drains, resets, and removes the spare worker without touching the control plane.

The cluster stays on Kubernetes v1.37.4 with kube-proxy in nftables mode and Flannel host-gw. Lesson 70 upgrades one minor version, from v1.37.4 to v1.38.0. The v1.38.0 binaries remain in /root/k8s-1.38.0 on kubeadm-cp.

Before joining, we verify that kubeadm-cp and kubeadm-w2 are Ready with all system pods Running, and that kubeadm-w3 has matching v1.37.4 kubeadm/kubelet binaries, containerd active, swap disabled, and TCP reachability to 172.17.0.2:6443.

The join uses `kubeadm token create --print-join-command`. Spare worker `kubeadm-w3` joins at `172.17.0.5`, becomes Ready, runs Flannel and kube-proxy with zero restarts, and runs a `busybox:1.37` test pod that resolves `kubernetes.default.svc.cluster.local` through CoreDNS (`10.96.0.10`) and receives `ok` from `https://10.96.0.1:443/healthz`.

`kubeadm certs check-expiration` shows leaf certificates expiring Jan 02, 2028 (364d) and certificate authorities expiring Dec 30, 2036 (9y). The worker kubelet client certificate subject is `CN=system:node:kubeadm-w3`.

Before reset, we run `kubectl cordon kubeadm-w3` and `kubectl drain kubeadm-w3 --ignore-daemonsets --delete-emptydir-data`, then `kubeadm reset -f` inside `kubeadm-w3`, and `kubectl delete node kubeadm-w3` from the control plane. `kubeadm-cp` and `kubeadm-w2` stay Ready for Lesson 70.

See `Lesson_69_Cheat_Sheet.pdf` and the course guide `COMMANDS_AND_EXPLANATIONS.md`.
