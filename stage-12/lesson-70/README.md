# Stage 12, Lesson 70 — Upgrade a kubeadm Cluster One Minor Version at a Time

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 12 — Cluster Installation, Lifecycle and Extension Interfaces (Lessons 67–74)

This lesson upgrades the two-node kubeadm cluster (`kubeadm-cp` and `kubeadm-w2`) one minor version, from Kubernetes `v1.37.4` to `v1.38.0`, following the official kubeadm upgrade sequence.

## Upgrade Sequence Verified Live

1. **Pre-upgrade check (`v1.37.4`)**: Verify both `kubeadm-cp` (`172.17.0.2`) and `kubeadm-w2` (`172.17.0.4`) are Ready, all 10 system pods are Running, and `/root/k8s-1.38.0/{kubeadm,kubectl,kubelet}` are staged on both nodes.
2. **Control plane (`kubeadm-cp`)**:
   - Upgrade `kubeadm` to `v1.38.0` and run `kubeadm upgrade plan v1.38.0`.
   - Run `kubeadm upgrade apply v1.38.0 --yes` (upgrades `etcd` `3.7.0-0` → `3.7.3-0`, `kube-apiserver`, `kube-controller-manager`, `kube-scheduler`, `kube-proxy` `v1.37.4` → `v1.38.0`, `CoreDNS` `v1.14.6` → `v1.15.0`, renews leaf certificates automatically, and preserves `kube-proxy` `mode: nftables`).
   - `kubectl drain kubeadm-cp --ignore-daemonsets --delete-emptydir-data`, install `kubelet` and `kubectl` `v1.38.0`, restart `kubelet`, and `kubectl uncordon kubeadm-cp`.
3. **Worker node (`kubeadm-w2`)**:
   - Upgrade `kubeadm` to `v1.38.0` and run `kubeadm upgrade node` inside `kubeadm-w2`.
   - `kubectl drain kubeadm-w2 --ignore-daemonsets --delete-emptydir-data`, install `kubelet` and `kubectl` `v1.38.0`, restart `kubelet`, and `kubectl uncordon kubeadm-w2`.
4. **Post-upgrade verification (`v1.38.0`)**:
   - Both nodes Ready on `v1.38.0`; `kubectl version` reports Client `v1.38.0` and Server `v1.38.0`.
   - `kubeadm certs check-expiration` confirms leaf certificates renewed.
   - A `busybox:1.37` test pod on `kubeadm-w2` resolves `kubernetes.default.svc.cluster.local` via `10.96.0.10` and gets `ok` from `https://10.96.0.1:443/healthz`.

The upgraded `v1.38.0` cluster stays healthy for Lesson 71 (etcd backup and restore with `etcdctl` snapshots).

See `Lesson_70_Cheat_Sheet.pdf` and the course guide `COMMANDS_AND_EXPLANATIONS.md`.
