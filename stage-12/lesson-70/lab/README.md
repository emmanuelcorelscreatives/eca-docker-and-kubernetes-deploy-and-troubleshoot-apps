# Lesson 70 Lab — Upgrade a kubeadm Cluster One Minor Version at a Time (v1.37.4 -> v1.38.0)

Files in this folder record the verified live upgrade outputs from `kubeadm-cp` (`172.17.0.2`) and `kubeadm-w2` (`172.17.0.4`).

- `ground_truth_capture.txt`: full verified pre-upgrade, `kubeadm upgrade plan`, `kubeadm upgrade apply`, control-plane drain/upgrade, worker `kubeadm upgrade node` + drain/upgrade, certificate renewal, and post-upgrade DNS/Service test outputs.
