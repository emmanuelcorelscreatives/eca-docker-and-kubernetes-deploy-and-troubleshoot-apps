# Lesson 71 Lab Design — Back Up and Restore etcd with etcdctl Snapshots

- **Cluster:** `kubeadm-cp` (`172.17.0.2`) and `kubeadm-w2` (`172.17.0.4`), Kubernetes `v1.38.0`, `etcd:3.7.3-0`.
- **Pre-lab safety:** Commit `kubeadm-cp:pre-l71-v1.38.0` snapshot before running any restore drill so we can restore cleanly if needed.
- **Prerequisites to verify after L70 completes:** Ensure `etcdctl` and `etcdutl` matching `v3.7.3` (or `v3.5/v3.6` compatible) are installed on `kubeadm-cp` (extract from etcd image or official release tarball if absent).
- **Exact commands to capture into `ground_truth_outputs.txt` before TTS/recording:**
  1. `b02`: `kubectl get nodes -o wide`, `etcdctl version && etcdutl version`, `nl -ba /etc/kubernetes/manifests/etcd.yaml | sed -n '...'`
  2. `b03`: `etcdctl endpoint health`, `etcdctl endpoint status -w table`, create `etcd-backup-demo` namespace, `release-info` ConfigMap, and `sentinel` Deployment.
  3. `b04`: `etcdctl snapshot save /root/etcd-backup-l71.db`, `etcdutl snapshot status /root/etcd-backup-l71.db -w table`.
  4. `b05`: `kubectl delete namespace etcd-backup-demo`, verify gone.
  5. `b06`: `etcdutl snapshot restore /root/etcd-backup-l71.db --data-dir=/var/lib/etcd-restore`, backup `/etc/kubernetes/manifests/etcd.yaml`, swap hostPath to `/var/lib/etcd-restore`, wait for API server recovery.
  6. `b07`: verify `kubectl get nodes -o wide`, `kubectl get all,cm -n etcd-backup-demo`, `etcdctl endpoint health && etcdctl endpoint status -w table`.
