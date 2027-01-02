# Stage 12, Lesson 71 — Back Up and Restore etcd with etcdctl Snapshots

Hands-on lab for backing up and restoring the live `etcd 3.7.3` datastore on a two-node Kubernetes `v1.38.0` `kubeadm` cluster (`kubeadm-cp` + `kubeadm-w2`).

## What you run
1. Inspect `/etc/kubernetes/manifests/etcd.yaml` for mutual TLS certificate paths, peer URL, and `/var/lib/etcd` hostPath.
2. Verify `etcdctl` and `etcdutl` (`3.7.3`) health and status, then create sentinel workloads (`etcd-backup-demo` namespace, `release-info` ConfigMap with `version=2027.71` and `owner=academy`, and `sentinel` Deployment).
3. Take an online snapshot with `etcdctl snapshot save /root/etcd-backup-l71.db` and validate it with `etcdutl snapshot status /root/etcd-backup-l71.db -w table`.
4. Simulate an accidental deletion (`kubectl delete namespace etcd-backup-demo`).
5. Restore offline into `/var/lib/etcd-restore` with `etcdutl snapshot restore` using matching `--name`, `--initial-cluster`, and `--initial-advertise-peer-urls`, repoint `/etc/kubernetes/manifests/etcd.yaml`, and flush the `kube-apiserver` watch cache (`kill -TERM $(pidof kube-apiserver)`).
6. Verify both nodes `Ready` on `v1.38.0`, restored ConfigMap and Deployment `Running`, and `etcdctl endpoint health` / `endpoint status`.

## Files
- `Lesson_71_Cheat_Sheet.pdf` — Printable command & verification reference
- `ground_truth_outputs.txt` — Real recorded outputs from the lab cluster
- `lab/LAB_DESIGN.md` — Topology and sequence notes
