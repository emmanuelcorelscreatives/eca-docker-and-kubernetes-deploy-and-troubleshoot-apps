# Stage 12, Lesson 68 — Build a Kubernetes Cluster with kubeadm and Install a CNI Plugin

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 12 — Cluster Installation, Lifecycle and Extension Interfaces (Lessons 67–74)

This lesson initializes the isolated lab node `kubeadm-cp` with kubeadm and installs Flannel as the CNI plugin.

The cluster is initialized on Kubernetes v1.37.4, one minor release below the latest stable v1.38.0. Lesson 67 installed the v1.38.0 binaries; those binaries are kept in `/root/k8s-1.38.0` on the node so Lesson 70 can upgrade one minor version, from v1.37.4 to v1.38.0. The v1.37.4 binaries are in `packages/`.

`kubeadm init` uses `--pod-network-cidr=10.244.0.0/16` and `--apiserver-advertise-address=172.17.0.2`, so Lesson 69 can join a second node on the same Docker bridge `kubeadm-stage12`.

Flannel v0.29.0 is installed with the `host-gw` backend. The default VXLAN backend fails on this container lab kernel with `failed to create vxlan device: operation not supported`. `host-gw` adds direct Layer 2 routes between node addresses for each node's pod subnet, which works because the control plane and the later worker share that bridge. The official reference CNI plugins v1.10.0 are extracted into `/opt/cni/bin` so the `bridge` plugin is present.

Docker's resolver `127.0.0.11` makes CoreDNS crash-loop. Inside the node only, kubelet uses `/etc/resolv-kubelet.conf` with `nameserver 198.18.0.53`.

See `Lesson_68_Cheat_Sheet.pdf` and the course guide `COMMANDS_AND_EXPLANATIONS.md`.
