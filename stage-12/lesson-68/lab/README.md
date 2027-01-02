# Lesson 68 Lab — Build a Kubernetes Cluster with kubeadm and Install a CNI Plugin

- Node: isolated privileged Debian 13 container `kubeadm-cp` (172.17.0.2) on Docker bridge `kubeadm-stage12`
- Kubernetes version: `v1.37.4` (one minor below latest stable `v1.38.0` for Lesson 70 upgrade path)
- Runtime: `containerd 2.4.4` (`SystemdCgroup = true`) + `runc 1.6.1`
- CNI: Flannel `v0.29.0` (`host-gw` backend) + official reference CNI plugins `v1.10.0`
- Pod CIDR: `10.244.0.0/16` | Service CIDR: `10.96.0.0/12`
