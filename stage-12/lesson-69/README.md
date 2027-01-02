# Stage 12, Lesson 69 — Join Worker Nodes, Manage kubeadm Certificates and Reset a Node Safely

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 12 — Cluster Installation, Lifecycle and Extension Interfaces (Lessons 67–74)

This lesson joins a worker to the kubeadm cluster built in Lesson 68, inspects kubeadm certificate expiration, and resets a spare worker without resetting the control plane.

The cluster stays on Kubernetes v1.37.4. Lesson 70 upgrades one minor version, from v1.37.4 to v1.38.0. The v1.38.0 binaries remain in /root/k8s-1.38.0 on kubeadm-cp.

A worker container created with a host cgroup namespace shares the host cgroup tree. When that worker kubelet ran, worker systemd stopped control-plane pod slices and etcd received SIGTERM. Workers kubeadm-w2 and spare kubeadm-w3 use a private cgroup namespace, so their systemd cannot see the control-plane slices. kubeadm-w2 stays joined and Ready. kubeadm-w1 remains NotReady because its kubelet is stopped.

The join uses kubeadm token create --print-join-command. The spare worker kubeadm-w3 joined at 172.17.0.5 and became Ready. kubeadm certs check-expiration shows leaf certificates expiring Jan 02, 2028 (364d) and certificate authorities expiring Dec 30, 2036 (9y). The worker kubelet client certificate subject is CN=system:node:kubeadm-w3.

kubeadm reset -f on kubeadm-w3 removes local node state only. kubectl delete node kubeadm-w3 removes the Node object. kubeadm-cp and kubeadm-w2 stay Ready.

See Lesson_69_Cheat_Sheet.pdf and the course guide COMMANDS_AND_EXPLANATIONS.md.
