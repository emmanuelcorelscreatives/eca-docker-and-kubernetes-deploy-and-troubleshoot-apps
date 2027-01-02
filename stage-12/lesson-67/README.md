# Stage 12, Lesson 67 — Prepare Linux Nodes for kubeadm: Runtime, Swap, Kernel Modules and sysctls

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 12 — Cluster Installation, Lifecycle and Extension Interfaces (Lessons 67–74)

This lesson prepares the isolated lab node `kubeadm-cp` for kubeadm.

Kubernetes 1.35 was the last release that supported containerd 1.x. This course uses Kubernetes 1.38.0, so the node installs containerd 2.4.4 and runc 1.6.1 from the official containerd and runc release files in `packages/`.

The node cannot reach package archives, so the containerd archive, the runc binary, the containerd service unit, and the Kubernetes 1.38.0 binaries are copied into `/root/packages`.

Do not enable swap on this node. Swap is not namespaced, and enabling swap inside the node also enables swap on the host.

`br_netfilter` is not listed as a separate module on this kernel. The bridge netfilter sysctls still exist, which shows that support is built in.

See `Lesson_67_Cheat_Sheet.pdf` and the course guide `COMMANDS_AND_EXPLANATIONS.md`.
