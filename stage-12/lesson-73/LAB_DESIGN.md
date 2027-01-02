# Stage 12, Lesson 73 — Lab Design: Extension Interfaces: CRI, CNI and CSI, and How Plugins Attach to Kubernetes

## Objective
Show how Kubernetes stays modular by delegating container execution, pod networking, and persistent storage to out-of-tree plugins over three clean contracts:
1. **CRI (Container Runtime Interface):** `kubelet` talks gRPC over `unix:///run/containerd/containerd.sock` to `containerd 2.4.4` (`cgroupDriver: systemd`, `io.containerd.runc.v2` shims, `k8s.io` namespace, `pause:3.10.2` pod sandboxes).
2. **CNI (Container Network Interface):** container runtime reads `/etc/cni/net.d/10-flannel.conflist` (`cniVersion: 1.0.0`) and invokes plugin binaries in `/opt/cni/bin/` (`flannel`, `bridge`, `host-local`, `portmap`, `loopback`) to wire pod network namespaces, veth pairs, and per-node PodCIDRs (`10.244.0.0/24`, `10.244.1.0/24`).
3. **CSI (Container Storage Interface):** `CSIDriver`, `CSINode`, `StorageClass`, and kubelet's plugin registration sockets under `/var/lib/kubelet/plugins_registry/` and `/var/lib/kubelet/plugins/` (controller sidecars: external-provisioner, external-attacher; node sidecar: node-driver-registrar).

## Capture Style
- Plain windowed `xterm` (`3360x1820` at `+240,+170` over `wallpaper_4k.png`), zero forced GUI/browser framing.
- Rolling 3-worker motion pool with 4x per-scene CDP auto-retry + live recording alongside.
