# Stage 12, Lesson 72 — Highly Available Control Planes: Stacked etcd, External etcd, Load Balancers

Hands-on lab building and failover-testing a real 3-node Kubernetes `v1.38.0` stacked-etcd HA control plane (`ha-cp1`, `ha-cp2`, `ha-cp3`) behind a live HAProxy Layer-4 TCP load balancer (`ha-lb` at `172.17.0.10:6443`).

## What you run
1. Configure and start HAProxy in `mode tcp` (Layer-4 TLS passthrough) on port `6443` with TCP health checks across `ha-cp1` (`172.17.0.11`), `ha-cp2` (`172.17.0.12`), and `ha-cp3` (`172.17.0.13`).
2. Initialize `ha-cp1` with `kubeadm init --config=/root/kubeadm-ha-stacked.yaml --upload-certs` (`controlPlaneEndpoint: "172.17.0.10:6443"`) and apply Flannel CNI.
3. Join `ha-cp2` and `ha-cp3` with `kubeadm join 172.17.0.10:6443 ... --control-plane --certificate-key ...` and verify 3 `Ready` control-plane nodes, 12 static Pods, 3-member `etcd 3.7.3` Raft quorum, active-standby Leases, and 3/3 HAProxy backends `UP`.
4. Trigger a live failover (`docker stop ha-cp1`): confirm HAProxy drops `ha-cp1`, `kubectl` stays responsive through `172.17.0.10:6443`, etcd increments the Raft term and elects a new leader on a 2-of-3 quorum, and `kube-controller-manager` / `kube-scheduler` Leases fail over automatically.
5. Recover `ha-cp1` (`docker start ha-cp1`) to 3/3 etcd health and HAProxy rotation, then compare `kubeadm-ha-external-etcd.yaml` (`etcd.external.endpoints` + mTLS paths) and odd-number Raft quorum math.

## Files
- `Lesson_72_Cheat_Sheet.pdf` — Printable command & HA architecture reference
- `ground_truth_outputs.txt` — Full real recorded outputs from the 3-node HA lab + live failover
- `lab/haproxy.cfg`, `lab/kubeadm-ha-stacked.yaml`, `lab/kubeadm-ha-external-etcd.yaml` — Real lab configs
