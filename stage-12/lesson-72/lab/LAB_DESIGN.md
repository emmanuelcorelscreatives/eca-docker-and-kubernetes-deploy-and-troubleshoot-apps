# Stage 12, Lesson 72 — Lab Design: Highly Available Control Planes (Stacked etcd, External etcd, Load Balancers)

## Topology
- **ha-lb** (`172.17.0.10:6443`, `haproxy:3.1-alpine`): Layer-4 TCP passthrough load balancer (`mode tcp`, `balance roundrobin`, `option tcp-check`, `fall 2 rise 2 inter 2s`) fronting all three API servers, plus live stats on `:8404/stats`.
- **ha-cp1** (`172.17.0.11`), **ha-cp2** (`172.17.0.12`), **ha-cp3** (`172.17.0.13`): Three real `kubeadm v1.38.0` control-plane nodes running `containerd 2.4.4` and stacked `etcd 3.7.3` on Docker network `kubeadm-stage12`.

## Live Sequence
1. Inspect `haproxy.cfg` and `kubeadm-ha-stacked.yaml` (`controlPlaneEndpoint: "172.17.0.10:6443"`, `etcd.local`) and confirm `ha-lb` is running.
2. Initialize `ha-cp1` with `kubeadm init --config=/root/kubeadm-ha-stacked.yaml --upload-certs`, install Flannel CNI, and inspect the uploaded `kubeadm-certs` Secret and control-plane join command.
3. Join `ha-cp2` and `ha-cp3` using `kubeadm join 172.17.0.10:6443 ... --control-plane --certificate-key ...` and verify 3 `Ready` control-plane nodes, 3 stacked `etcd 3.7.3` Raft members, leader election Leases, and all 3 HAProxy backends `UP`.
4. Trigger a live failover (`docker stop ha-cp1`): prove HAProxy marks `ha-cp1` `DOWN` while `kubectl` stays responsive through `172.17.0.10:6443`, etcd elects a new Raft leader on a higher term with 2-of-3 quorum, and `kube-controller-manager` and `kube-scheduler` leases fail over automatically.
5. Recover `ha-cp1` (`docker start ha-cp1`) and verify full 3-of-3 etcd health, Raft catch-up, and HAProxy recovery.
6. Walk through `kubeadm-ha-external-etcd.yaml` comparing stacked vs. external etcd trade-offs and odd-number Raft quorum math.
