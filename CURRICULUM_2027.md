# Docker and Kubernetes 2027: Deploy and Troubleshoot Apps — Curriculum Proposal v2 (Industry-Standard Revision)

**Course:** Docker and Kubernetes 2027: Deploy and Troubleshoot Apps
**Hub priority:** #2 (Tier 1, technical) · **Repo:** emmanuelcorelscreatives/eca-docker-and-kubernetes-deploy-and-troubleshoot-apps
**Academy:** Emmanuel Corels Academy · **Instructor:** Emmanuel Corels
**Status:** APPROVED by Emmanuel Corels on 2026-12-30. Claimed by bot-5 in the hub (commit 3951114); production starts after General Video #25.
**Structure:** 16 stages, **103 hands-on lessons**, plus a 10+ minute Course Introduction built last and placed at position #1 (Free Preview ON, Udemy promo video, zero GitHub links).
**Balance:** Docker half = Lessons 1–26 (26 lessons, 25% of the course; v1 had 29 of 68 = 43%). Kubernetes half = Lessons 27–103 (77 lessons, 75%).
**Project thread:** the Python **Catalog** web app backed by **PostgreSQL**, carried forward from the existing repo. Students package, run, deploy, secure, observe, scale, back up, break and repair it, then hand it over.
**Benchmark:** the official CNCF exam curricula at https://github.com/cncf/curriculum (repo last updated 2026-12-11). I read the actual PDFs: CKA, CKAD and CKS in full, and KCNA, CGOA and CNPA for context. The course covers the competencies relevant to deploying and troubleshooting apps. It is not three full certification-prep courses.

## What changed from v1

1. **Benchmarked against CNCF curricula.** Added a mapping table from CKA, CKAD and CKS domains to lessons (below).
2. **Docker rebalanced from 43% to 25%.** Merged overlapping basics: lifecycle + ports/env; network drivers + DNS; build context + layers/cache; Compose healthchecks + configuration. Docker troubleshooting moved from the old Kubernetes troubleshooting stage into the Docker half (Lesson 25).
3. **New cluster-operations stage (Stage 12):** kubeadm node preparation, cluster build, joins and certificates, upgrades, etcd backup and restore, HA control-plane concepts, and CRI/CNI/CSI.
4. **New application topics:** multi-container Pods (init, sidecar), blue/green and canary deployments, CRDs and operators, ResourceQuotas and LimitRanges, and API deprecations.
5. **Security split out of one lesson into a 10-lesson stage (Stage 13):** RBAC, security contexts and Pod Security Admission, admission policy (ValidatingAdmissionPolicy and Kyverno), external secrets, image signature verification, manifest linting, audit logs, runtime security (Falco), and kube-bench CIS review.
6. **Supply chain:** Cosign signing and verification added to the Docker half (Lesson 24) and enforced at admission in Lesson 79.
7. **TLS:** cert-manager certificates on a Gateway HTTPS listener (Lesson 48).
8. **NetworkPolicies** now has its own lesson (47), separate from Milestone 5.
9. **Operations topics added (Stage 14):** log aggregation, alerting, OpenTelemetry tracing, Velero backup and restore, managed cloud Kubernetes overview, node autoscaling (Lesson 57), cost awareness, and an AI inference workload.
10. **Troubleshooting:** every Kubernetes stage ends with a troubleshooting drill (Stages 7–14). The dedicated stage (Stage 15) now also covers node failures with crictl, journalctl and systemctl, and control-plane failures through static Pods.
11. **Learning order:** workloads, networking and storage come before release strategies and Helm, and kubeadm cluster operations come after students can run apps. The troubleshooting method is introduced before the first Kubernetes drill.
12. **Hands-on feasibility:** every cloud-only topic has a local equivalent or a clearly scoped walkthrough (see the feasibility notes).

## Academy conventions carried over

- Unhurried, line-by-line how-and-why teaching at or above the Ollama course floor; 8–10+ minutes per lesson.
- Real from-scratch installs with full-browser provenance (official download pages, address bar visible).
- Balanced GUI and CLI: VS Code with Docker and Kubernetes extensions, Docker Desktop, Headlamp, Grafana, Argo CD UI, Jaeger UI, browser views of the app, plus the terminal (`corels@ecacademy-lab`).
- `COMMANDS_AND_EXPLANATIONS.md` linked at the top of `README.md`, plus a text-selectable PDF on Udemy Section 1 / Lecture 1. Stage finales include `challenge/` + `solution/` and a 1-page PDF cheat sheet.
- Every lesson title, including the Course Introduction, is 80 characters or fewer. Year-stamped titles use 2027. No sponsors.
- Existing repo: the older 14-module, 84-lesson edition (commit `c3f9a0a`, 2026-12-13) is still there. The rebuild should replace the legacy layout under the purge-and-rebuild rule.

## Verified toolchain (official sources, checked 2026-12-30)

| Tool | Latest verified | Source |
|---|---|---|
| Docker Engine | 29.10.2 | https://docs.docker.com/engine/release-notes/29/ |
| Docker Desktop | 4.103.0 | https://docs.docker.com/desktop/release-notes/ |
| Docker Compose | v5.8.1 | https://github.com/docker/compose/releases/tag/v5.8.1 |
| Docker Buildx / BuildKit | v0.39.1 / v0.35.2 | https://github.com/docker/buildx/releases/tag/v0.39.1 · https://github.com/moby/buildkit/releases/tag/v0.35.2 |
| containerd | 2.4.4 | https://github.com/containerd/containerd/releases/tag/v2.4.4 |
| Kubernetes / kubectl / kubeadm | 1.38.0 (supported: 1.38, 1.37, 1.36) | https://kubernetes.io/releases/ · https://dl.k8s.io/release/stable.txt |
| cri-tools (crictl) | v1.38.0 | https://github.com/kubernetes-sigs/cri-tools/releases/tag/v1.38.0 |
| Helm | v4.3.3 (Helm 3 security patches end Feb 2027) | https://github.com/helm/helm/releases/tag/v4.3.3 · https://helm.sh/blog/helm-v3-end-of-life |
| Kustomize | v5.8.3 | https://github.com/kubernetes-sigs/kustomize/releases/tag/kustomize/v5.8.3 |
| Gateway API | v1.7.1 | https://github.com/kubernetes-sigs/gateway-api/releases/tag/v1.7.1 |
| kind / minikube / k3s | v0.33.0 (K8s 1.37.0 default) / v1.39.0 (K8s v1.37.0 default) / v1.37.4+k3s1 | https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0 · https://github.com/kubernetes/minikube/releases/tag/v1.39.0 · https://github.com/k3s-io/k3s/releases/tag/v1.37.4+k3s1 |
| Cilium / Calico (CNI options) | v1.20.6 / v3.33.1 | https://github.com/cilium/cilium/releases/tag/v1.20.6 · https://github.com/projectcalico/calico/releases/tag/v3.33.1 |
| Cosign | v3.1.7 | https://github.com/sigstore/cosign/releases/tag/v3.1.7 |
| Sigstore Policy Controller | v0.15.1 | https://github.com/sigstore/policy-controller/releases/tag/v0.15.1 |
| cert-manager | v1.22.0 (docs list 1.22 as supported; Gateway support documented) | https://github.com/cert-manager/cert-manager/releases/tag/v1.22.0 · https://cert-manager.io/docs/usage/gateway/ |
| External Secrets Operator | v3.0.0 (Kubernetes provider available for local labs) | https://github.com/external-secrets/external-secrets/releases · https://external-secrets.io/latest/provider/kubernetes/ |
| OpenBao / HashiCorp Vault (local secret store options) | v2.7.4 / v2.2.3 | https://github.com/openbao/openbao/releases/tag/v2.7.4 · https://github.com/hashicorp/vault/releases/tag/v2.2.3 |
| Kyverno | v1.20.0 | https://github.com/kyverno/kyverno/releases/tag/v1.20.0 |
| kubeconform | v0.8.0 | https://github.com/yannh/kubeconform/releases/tag/v0.8.0 |
| KubeLinter | v0.8.3 (stackrox/kube-linter) | https://github.com/stackrox/kube-linter/releases/tag/v0.8.3 |
| Pluto (deprecated API checks) | v5.24.7 | https://github.com/FairwindsOps/pluto/releases |
| kube-bench (CIS) | v0.17.0 | https://github.com/aquasecurity/kube-bench/releases/tag/v0.17.0 |
| Falco | 0.45.2 | https://github.com/falcosecurity/falco/releases/tag/0.45.2 |
| Velero | v1.19.0 (repo now velero-io/velero) | https://github.com/velero-io/velero/releases/tag/v1.19.0 · https://velero.io/docs/v1.19/ |
| SeaweedFS (local S3-compatible store option) | 4.59 | https://github.com/seaweedfs/seaweedfs/releases/tag/4.59 |
| OpenTelemetry Operator / Collector | v0.165.0 / v0.167.0 | https://github.com/open-telemetry/opentelemetry-operator/releases/tag/v0.165.0 · https://github.com/open-telemetry/opentelemetry-collector-releases/releases/tag/v0.167.0 |
| Jaeger / Grafana Tempo (trace backends) | v2.23.0 / v3.1.2 | https://github.com/jaegertracing/jaeger/releases/tag/v2.23.0 · https://github.com/grafana/tempo/releases/tag/v3.1.2 |
| Prometheus Operator / Alertmanager | v0.96.0 / v0.35.1 | https://github.com/prometheus-operator/prometheus-operator/releases/tag/v0.96.0 · https://github.com/prometheus/alertmanager/releases/tag/v0.35.1 |
| kube-prometheus-stack chart | 96.13.1 | https://github.com/prometheus-community/helm-charts/releases |
| Grafana Loki / Fluent Bit | v3.7.11 / v5.2.2 | https://github.com/grafana/loki/releases/tag/v3.7.11 · https://github.com/fluent/fluent-bit/releases/tag/v5.2.2 |
| metrics-server | v0.9.2 | https://github.com/kubernetes-sigs/metrics-server/releases/tag/v0.9.2 |
| Cluster Autoscaler | chart 9.61.0; newest versioned release cluster-autoscaler-1.36.2 | https://github.com/kubernetes/autoscaler/releases |
| Karpenter (mentioned as an alternative) | docs show v1.16 as latest | https://karpenter.sh/ |
| OpenCost | v1.122.0 | https://github.com/opencost/opencost/releases/tag/v1.122.0 |
| Argo CD / Argo Rollouts (optional progressive delivery) | v3.6.7 / v1.11.0 | https://github.com/argoproj/argo-cd/releases/tag/v3.6.7 · https://github.com/argoproj/argo-rollouts/releases/tag/v1.11.0 |
| Flux | v2.10.2 | https://github.com/fluxcd/flux2/releases/tag/v2.10.2 |
| Docker Scout CLI / Trivy | v1.30.0 / v0.77.0 | https://github.com/docker/scout-cli/releases/tag/v1.30.0 · https://github.com/aquasecurity/trivy/releases/tag/v0.77.0 |
| KServe (mentioned as the production model-serving option) | v0.21.0 | https://github.com/kserve/kserve/releases/tag/v0.21.0 |

Other verified facts: Ingress NGINX maintenance stopped in March 2026 (https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/). The containerd image store is the default for fresh Docker Engine 29.0+ installs (https://docs.docker.com/engine/storage/containerd/). kubeadm upgrades must go one minor version at a time (https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/).

---

## Course Introduction (built last, position #1)
- **00. Course Introduction: Docker and Kubernetes 2027 — Deploy and Troubleshoot Apps** (10+ minutes, real clips from every stage, Free Preview ON)

## Stage 1 — Docker Foundations and a Real Lab from Scratch (Lessons 1–4)
1. Containers vs Virtual Machines: Images, Containers, Registries and Orchestrators
2. Meet the Catalog App: The Project We Package, Deploy, Break and Repair
3. Install Docker Engine on Linux from Scratch and Check the containerd Image Store
4. Docker Desktop, VS Code Docker Extension and the CLI: One Workflow, Three Views

## Stage 2 — Images, Containers and the Docker CLI (Lessons 5–7)
5. Run, Inspect and Read Logs from Your First Containers: run, ps, logs and exec
6. Images, Tags, Digests and the Local Image Store: Pulling from Docker Hub
7. Container Lifecycle, Ports, Environment Variables and Resource Limits

## Stage 3 — Dockerfiles and BuildKit Builds (Lessons 8–12)
8. Write Your First Dockerfile Line by Line: FROM, WORKDIR, COPY, RUN and CMD
9. Build Context, .dockerignore, Image Layers and the Build Cache
10. ENTRYPOINT vs CMD, Shell vs Exec Form, and Signals When a Container Stops
11. Multi-Stage Builds: Small, Clean Runtime Images for the Catalog App
12. BuildKit and Buildx: Build Secrets, Cache Mounts and Multi-Platform Images

## Stage 4 — Docker Networking and Storage (Lessons 13–16)
13. Docker Networks and Container DNS: Bridge, Host, None and User-Defined Networks
14. Bind Mounts, Named Volumes and tmpfs: Where Container Data Really Lives
15. Volumes in Practice: Permissions, Backups, Restore and docker volume Commands
16. Milestone 1 — Containerize the Catalog App with a DB Volume and Private Network

## Stage 5 — Docker Compose for Multi-Container Apps (Lessons 17–20)
17. Docker Compose from Scratch: Services, Networks and Volumes in compose.yaml
18. Compose Healthchecks, Dependencies, .env Files, Profiles and Overrides
19. Compose for Development: Watch Mode, Bind-Mounted Code and Compose Secrets
20. Milestone 2 — Run the Catalog + PostgreSQL Stack with Secrets and Healthchecks

## Stage 6 — Docker Security, Supply Chain and Docker Troubleshooting (Lessons 21–26)
21. Container Security: Non-Root Users, Capabilities, Read-Only Root and Isolation
22. Registries: Tag, Push and Pull Images with Docker Hub and GHCR
23. Image Scanning and SBOMs with Docker Scout and Trivy: Fixing Findings
24. Sign and Verify Container Images with Cosign and Sigstore
25. Docker Troubleshooting: Build Failures, Exited Containers, Ports and Volumes
26. Milestone 3 — Ship a Hardened, Scanned, Signed and Digest-Pinned Catalog Image

## Stage 7 — Kubernetes Architecture and Local Clusters (Lessons 27–33)
27. Why Kubernetes: From One Docker Host to a Self-Healing Cluster
28. Kubernetes Architecture: API Server, etcd, Scheduler, Controllers and kubelet
29. Install kubectl and kind from Scratch and Create a Multi-Node Local Cluster
30. minikube, k3s and Docker Desktop Kubernetes: Comparing Local Clusters
31. kubectl Fluency, Namespaces, Labels, API Resources and the Headlamp UI
32. A Troubleshooting Method: Start from the Symptom and Follow the Evidence
33. Troubleshooting Drill: kubeconfig, Contexts, Wrong Namespace and kubectl Errors

## Stage 8 — Workloads, Multi-Container Pods, Configuration and Health (Lessons 34–42)
34. Pods Explained: YAML Manifests, kubectl apply, describe and the Pod Lifecycle
35. Multi-Container Pods: Init Containers, Sidecars and Shared Volumes
36. ReplicaSets and Deployments: Desired State, Self-Healing and Rolling Updates
37. Jobs, CronJobs, DaemonSets and StatefulSets: Choosing the Right Workload
38. ConfigMaps: Externalize Configuration as Environment Variables and Files
39. Secrets: Creating, Mounting and Protecting Sensitive Data in Kubernetes
40. Health Probes and Graceful Shutdown: Startup, Readiness and Liveness Checks
41. Milestone 4 — Deploy Catalog on Kubernetes with Config, Secrets and Probes
42. Troubleshooting Drill: Pending Pods, CrashLoopBackOff and Failing Probes

## Stage 9 — Services, Gateway API, NetworkPolicies and TLS (Lessons 43–50)
43. Services and ClusterIP: Stable Virtual IPs, Selectors, Endpoints and CoreDNS
44. NodePort, LoadBalancer and Port Forwarding: Reaching Services from Outside
45. Ingress, the Ingress NGINX Retirement and Gateway API Basics
46. Gateway API Routing: Paths, Hostnames, Header Rules and Traffic Splitting
47. NetworkPolicies: Default Deny, Allow Rules and Testing Pod-to-Pod Traffic
48. TLS for Exposed Apps: cert-manager Certificates on a Gateway HTTPS Listener
49. Milestone 5 — Expose Catalog Through a TLS Gateway with NetworkPolicies
50. Troubleshooting Drill: Service, DNS, Gateway, TLS and NetworkPolicy Failures

## Stage 10 — Storage, Scheduling, Quotas, Scaling and Rollbacks (Lessons 51–59)
51. PersistentVolumes, PersistentVolumeClaims, StorageClasses and Access Modes
52. StatefulSets with Persistent Storage: Run PostgreSQL Reliably on Kubernetes
53. Requests, Limits and QoS: OOMKilled, CPU Throttling and Pod-Level Resources
54. ResourceQuotas and LimitRanges: Fair Sharing and Defaults per Namespace
55. Scheduling: Node Selectors, Affinity, Taints, Tolerations and Topology Spread
56. Workload Scaling: Horizontal Pod Autoscaler and Pod Disruption Budgets
57. Node Autoscaling: Cluster Autoscaler Concepts and a Local Scale-Out Walkthrough
58. Rollbacks and Rollout Failures: Rollout History, Undo and Stuck Deployments
59. Troubleshooting Drill: PVC Pending, Quota Rejections and Unschedulable Pods

## Stage 11 — Release Strategies, Helm, Kustomize, CRDs and Operators (Lessons 60–66)
60. Blue/Green and Canary Deployments with Services, Labels and Gateway Traffic
61. Kustomize: Bases, Overlays and Patches for Dev, Staging and Production
62. Helm 4: Install Charts, Values and Templates, Upgrade and Roll Back Releases
63. Build Your Own Helm Chart for the Catalog App, Line by Line
64. CRDs and Operators: Extend the Kubernetes API and Install an Operator
65. API Deprecations: apiVersion Changes, Release Notes and Checking with Pluto
66. Troubleshooting Drill: Failed Helm Upgrades, Bad Overlays and Stuck CRDs

## Stage 12 — Cluster Installation, Lifecycle and Extension Interfaces (Lessons 67–74)
67. Prepare Linux Nodes for kubeadm: Runtime, Swap, Kernel Modules and sysctls
68. Build a Kubernetes Cluster with kubeadm and Install a CNI Plugin
69. Join Worker Nodes, Manage kubeadm Certificates and Reset a Node Safely
70. Upgrade a kubeadm Cluster One Minor Version at a Time
71. Back Up and Restore etcd with etcdctl Snapshots
72. Highly Available Control Planes: Stacked etcd, External etcd, Load Balancers
73. Extension Interfaces: CRI, CNI and CSI, and How Plugins Attach to Kubernetes
74. Troubleshooting Drill: Failed kubeadm init or join, CNI Errors, Node NotReady

## Stage 13 — Cluster and Workload Security (Lessons 75–84)
75. ServiceAccounts and RBAC: Roles, Bindings and Least-Privilege Access
76. Security Contexts, Capabilities, seccomp and Pod Security Admission
77. Admission Control and Policy: ValidatingAdmissionPolicy and Kyverno
78. External Secrets Management with External Secrets Operator and a Local Vault
79. Verify Signed Images at Admission with Policy Controller and Kyverno
80. Manifest Linting and Static Analysis with kubeconform and KubeLinter
81. Audit Logs: Enable Auditing and Trace Who Changed What in the Cluster
82. Runtime Security Basics: Falco Rules, Immutable Containers and Threat Detection
83. CIS Benchmark Review with kube-bench: Checking Control-Plane and Node Settings
84. Troubleshooting Drill: Forbidden Errors, Rejected Pods and Policy Denials

## Stage 14 — Observability, Backup, Cloud Platforms, Cost and AI Workloads (Lessons 85–93)
85. Metrics and Dashboards: Metrics Server, Prometheus and Grafana
86. Log Aggregation: Collect and Search Cluster Logs with Fluent Bit and Loki
87. Alerting with Prometheus Rules and Alertmanager: From Symptom to Notification
88. Distributed Tracing with OpenTelemetry: Instrumentation, Collector and Traces
89. Workload Backup and Restore with Velero and Local Object Storage
90. Managed Kubernetes Overview: EKS, GKE and AKS Compared with Local Clusters
91. Cost Awareness: Requests vs Usage, Idle Capacity, Right-Sizing and OpenCost
92. Run an AI Inference Workload on Kubernetes with a Local CPU Model Server
93. Troubleshooting Drill: Missing Metrics, Silent Logs and a Failed Restore

## Stage 15 — Dedicated Troubleshooting: Apps, Networking, Nodes and Control Plane (Lessons 94–98)
94. Debugging Applications: Logs, Previous Logs, Events and kubectl debug
95. Debugging Services and Networking from the Client to the Pod
96. Troubleshoot Nodes with crictl, journalctl and systemctl: NotReady and Pressure
97. Troubleshoot Control-Plane Components: Static Pods, API Server, etcd, Scheduler
98. Incident Drill: A Seeded Failure Across App, Network, Node and Control Plane

## Stage 16 — CI/CD, GitOps and the End-to-End Capstone (Lessons 99–103)
99. CI/CD with GitHub Actions: Test, Lint, Build, Scan, Sign, Push and Deploy
100. GitOps Basics with Argo CD: Desired State in Git, Sync, Drift and Self-Heal
101. Capstone Part 1 — Package the Production Catalog Stack (Compose, Images, Helm)
102. Capstone Part 2 — Deploy with Gateway TLS, Policies, Storage, Scaling, Metrics
103. Capstone Part 3 — Incident Drill: Diagnose, Restore, Roll Back and Hand Over

---

## CNCF curriculum mapping (CKA / CKAD / CKS → lessons)

| Exam | Domain (weight) | Competency | Lessons |
|---|---|---|---|
| CKA | Cluster Architecture, Installation and Configuration (25%) | RBAC | 75, 84 |
| CKA | Cluster Architecture, Installation and Configuration (25%) | Prepare infrastructure; create and manage clusters with kubeadm; cluster lifecycle | 67, 68, 69, 70, 74 |
| CKA | Cluster Architecture, Installation and Configuration (25%) | Highly available control plane | 72 |
| CKA | Cluster Architecture, Installation and Configuration (25%) | Helm and Kustomize to install cluster components | 61, 62, 85 |
| CKA | Cluster Architecture, Installation and Configuration (25%) | Extension interfaces (CNI, CSI, CRI) | 51, 68, 73 |
| CKA | Cluster Architecture, Installation and Configuration (25%) | CRDs and operators | 64, 66 |
| CKA | Workloads and Scheduling (15%) | Deployments, rolling updates and rollbacks | 36, 58 |
| CKA | Workloads and Scheduling (15%) | ConfigMaps and Secrets | 38, 39 |
| CKA | Workloads and Scheduling (15%) | Workload autoscaling | 56 |
| CKA | Workloads and Scheduling (15%) | Self-healing primitives; admission and scheduling (limits, affinity) | 35, 36, 53, 55 |
| CKA | Services and Networking (20%) | Pod connectivity; CoreDNS | 43, 50 |
| CKA | Services and Networking (20%) | Network Policies | 47, 49 |
| CKA | Services and Networking (20%) | ClusterIP, NodePort, LoadBalancer, endpoints | 43, 44 |
| CKA | Services and Networking (20%) | Gateway API; Ingress controllers and Ingress resources | 45, 46, 48 |
| CKA | Storage (10%) | StorageClasses and dynamic provisioning; volume types, access modes, reclaim policies; PV and PVC | 51, 52, 59 |
| CKA | Troubleshooting (30%) | Clusters and nodes; cluster components | 74, 96, 97, 98 |
| CKA | Troubleshooting (30%) | Monitor cluster and application resource usage | 53, 85, 91 |
| CKA | Troubleshooting (30%) | Container output streams | 86, 94 |
| CKA | Troubleshooting (30%) | Services and networking | 50, 95 |
| CKAD | Application Design and Build (20%) | Define, build and modify container images | 8, 9, 10, 11, 12, 16 |
| CKAD | Application Design and Build (20%) | Right workload resource (Deployment, DaemonSet, CronJob) | 36, 37 |
| CKAD | Application Design and Build (20%) | Multi-container Pod patterns (sidecar, init) | 35 |
| CKAD | Application Design and Build (20%) | Persistent and ephemeral volumes | 14, 15, 51, 52 |
| CKAD | Application Deployment (20%) | Deployment strategies (blue/green, canary) | 60 |
| CKAD | Application Deployment (20%) | Deployments and rolling updates | 36, 58 |
| CKAD | Application Deployment (20%) | Helm; Kustomize | 61, 62, 63 |
| CKAD | Application Observability and Maintenance (15%) | API deprecations | 65 |
| CKAD | Application Observability and Maintenance (15%) | Probes and health checks | 40 |
| CKAD | Application Observability and Maintenance (15%) | CLI monitoring tools; container logs; debugging | 42, 85, 86, 94 |
| CKAD | Application Environment, Configuration and Security (25%) | CRDs and operators | 64 |
| CKAD | Application Environment, Configuration and Security (25%) | Authentication, authorization and admission control | 75, 77 |
| CKAD | Application Environment, Configuration and Security (25%) | Requests, limits, quotas | 53, 54 |
| CKAD | Application Environment, Configuration and Security (25%) | ConfigMaps, Secrets, ServiceAccounts | 38, 39, 75, 78 |
| CKAD | Application Environment, Configuration and Security (25%) | SecurityContexts, capabilities | 21, 76 |
| CKAD | Services and Networking (20%) | NetworkPolicies | 47 |
| CKAD | Services and Networking (20%) | Provide and troubleshoot access via services; Ingress rules | 43, 44, 45, 50, 95 |
| CKS | Cluster Setup (15%) | Network policies to restrict cluster access | 47 |
| CKS | Cluster Setup (15%) | CIS benchmark review | 83 |
| CKS | Cluster Setup (15%) | Ingress with TLS | 48 |
| CKS | Cluster Setup (15%) | Verify platform binaries | 3, 29, 67 (checksum verification during installs) |
| CKS | Cluster Hardening (15%) | RBAC; service account caution; restrict API access | 75, 84 |
| CKS | Cluster Hardening (15%) | Upgrade Kubernetes to avoid vulnerabilities | 70 |
| CKS | System Hardening (10%) | AppArmor, seccomp; minimize host footprint | 21, 76 |
| CKS | Minimize Microservice Vulnerabilities (20%) | Pod Security Standards; manage secrets | 39, 76, 78 |
| CKS | Minimize Microservice Vulnerabilities (20%) | Isolation techniques | 21, 76 |
| CKS | Supply Chain Security (20%) | Minimize base image footprint | 11 |
| CKS | Supply Chain Security (20%) | SBOM, CI/CD, artifact repositories | 22, 23, 99 |
| CKS | Supply Chain Security (20%) | Sign and validate artifacts | 24, 79 |
| CKS | Supply Chain Security (20%) | Static analysis of workloads and images | 23, 80 |
| CKS | Monitoring, Logging and Runtime Security (20%) | Audit logs | 81 |
| CKS | Monitoring, Logging and Runtime Security (20%) | Behavioral analytics; runtime immutability | 76, 82 |

Context from the associate curricula: KCNA (Kubernetes fundamentals, orchestration, application delivery, debugging, observability) is covered across Stages 7–15. CGOA (declarative, versioned, pulled, continuously reconciled; drift; rollback) maps to Lesson 100. CNPA (platform observability with traces, metrics, logs and events; policy engines; security in CI/CD; incident response; CRDs and operators) maps to Lessons 64, 77, 85–88 and 99.

Out of scope on purpose, to keep the course focused on deploying and troubleshooting apps: service-mesh encryption (Cilium/Istio mTLS), protecting node metadata endpoints on specific clouds, and deep kernel hardening.

## Hands-on feasibility notes

- **kubeadm cluster (67–72, 74):** built in disposable local Linux VMs (for example multipass, Vagrant or KVM guests) or containers, recorded from scratch. Upgrades go from 1.37 to 1.38, one minor at a time. etcd snapshots are taken and restored on the same lab cluster.
- **HA control plane (72):** concepts are taught with diagrams and the kubeadm HA documentation. The lab shows a stacked-etcd topology on local VMs where resources allow; otherwise it is a scoped walkthrough of the configuration and failover behavior.
- **TLS with cert-manager (48):** uses a local self-signed or private CA issuer, so no public DNS or ACME account is needed. Optionally shows the ACME flow as a walkthrough.
- **External secrets (78):** External Secrets Operator reads from a local OpenBao/Vault dev server or from a Kubernetes Secret through the Kubernetes provider.
- **Image signing (24, 79):** Cosign key-pair signing works fully offline. Keyless signing is shown as a scoped walkthrough because it needs an OIDC login.
- **Node autoscaling (57):** Cluster Autoscaler needs a cloud provider. The lesson explains how it decides to scale, then demonstrates the same outcome locally by adding and removing kind worker nodes and watching Pending Pods schedule. Managed-cloud autoscaling is shown as a scoped walkthrough.
- **Managed Kubernetes (90):** a scoped walkthrough of the official EKS, GKE and AKS docs and consoles, comparing control plane, node pools, load balancers and storage with the local cluster. No paid resources are required.
- **Velero (89):** backs up to a local S3-compatible object store running in the lab, using file-system backup for volumes.
- **Cost awareness (91):** OpenCost runs locally on kind with Prometheus. Cloud price lists are used only as reference data.
- **AI inference (92):** a small CPU model server (for example Ollama with a small model, already used in the academy's Ollama course) deployed as a Deployment with a Service, probes and resource limits. KServe is introduced as the production option.
- **Tracing (88):** OpenTelemetry Collector plus Jaeger or Tempo in the local cluster. The Catalog app is instrumented step by step.

## Suggested repo layout for the rebuild
```
README.md                      (links COMMANDS_AND_EXPLANATIONS.md at the top; indexes stages and lessons)
COMMANDS_AND_EXPLANATIONS.md
CURRICULUM_2027.md
app/                           (Catalog app, carried forward and modernized)
stages/stage-01/lesson-01-.../ (lesson README, resources, challenge/ and solution/ on stage finales)
```
