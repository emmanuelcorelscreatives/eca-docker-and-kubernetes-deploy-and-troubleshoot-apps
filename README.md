# Docker and Kubernetes 2027: Deploy and Troubleshoot Apps

> **Companion Command & Explanation Guide:** [**COMMANDS_AND_EXPLANATIONS.md**](COMMANDS_AND_EXPLANATIONS.md) — every command used across the course, copy-pasteable with line-by-line how-and-why explanations.
>
> **Full 103-Lesson Syllabus:** [**CURRICULUM_2027.md**](CURRICULUM_2027.md)

**Instructor:** Emmanuel Corels · **Academy:** [Emmanuel Corels Academy](https://www.emmanuelcorels.com) · **YouTube:** [@emmanuelcorels](https://www.youtube.com/@emmanuelcorels)

## About This Course

A complete, hands-on 2027 engineering course covering **Docker** (Stages 1–6, Lessons 1–26) and **Kubernetes** (Stages 7–16, Lessons 27–103) from first principles through production deployment, security, observability, cluster operations, and systematic troubleshooting.

Throughout the course you build, containerize, deploy, secure, observe, scale, back up, intentionally break, and repair the **Catalog** Python web application backed by **PostgreSQL** (`app/`).

## Verified 2027 Software Stack

| Component | Version |
|---|---|
| Docker Engine | 29.10.2 |
| Docker Desktop | 4.103.0 |
| Docker Compose | v5.8.1 |
| Docker Buildx / BuildKit | v0.39.1 / v0.35.2 |
| containerd | 2.4.4 |
| Kubernetes / kubectl / kubeadm | 1.38.0 |
| Helm | v4.3.3 |
| Kustomize | v5.8.3 |
| Gateway API | v1.7.1 |

## Repository Layout

```text
README.md                      Course overview and stage index
COMMANDS_AND_EXPLANATIONS.md   Copy-pasteable commands with line-by-line explanations
CURRICULUM_2027.md             Complete 16-stage, 103-lesson 2027 curriculum
app/                           Catalog Python web application (PostgreSQL-backed)
tests/                         Automated tests for the Catalog application
stages/                        Stage-by-stage lesson notes, manifests, and challenges
```

## Course Stages (16 Stages · 103 Lessons)

- Stage 1 — Docker Foundations and a Real Lab from Scratch (Lessons 1–4)
- Stage 2 — Images, Containers and the Docker CLI (Lessons 5–7)
- Stage 3 — Dockerfiles and BuildKit Builds (Lessons 8–12)
- Stage 4 — Docker Networking and Storage (Lessons 13–16)
- Stage 5 — Docker Compose for Multi-Container Apps (Lessons 17–20)
- Stage 6 — Docker Security, Supply Chain and Docker Troubleshooting (Lessons 21–26)
- Stage 7 — Kubernetes Architecture and Local Clusters (Lessons 27–33)
- Stage 8 — Workloads, Multi-Container Pods, Configuration and Health (Lessons 34–42)
- Stage 9 — Services, Gateway API, NetworkPolicies and TLS (Lessons 43–50)
- Stage 10 — Storage, Scheduling, Quotas, Scaling and Rollbacks (Lessons 51–59)
- Stage 11 — Release Strategies, Helm, Kustomize, CRDs and Operators (Lessons 60–66)
- Stage 12 — Cluster Installation, Lifecycle and Extension Interfaces (Lessons 67–74)
- Stage 13 — Cluster and Workload Security (Lessons 75–84)
- Stage 14 — Observability, Backup, Cloud Platforms, Cost and AI Workloads (Lessons 85–93)
- Stage 15 — Dedicated Troubleshooting: Apps, Networking, Nodes and Control Plane (Lessons 94–98)
- Stage 16 — CI/CD, GitOps and the End-to-End Capstone (Lessons 99–103)

### Published / In-Production Lessons

- **Stage 1, Lesson 1:** [Containers vs Virtual Machines: Images, Containers, Registries and Orchestrators](stages/stage-01/lesson-01-containers-vs-virtual-machines/README.md)
- **Stage 1, Lesson 2:** [Meet the Catalog App: The Project We Package, Deploy, Break and Repair](stages/stage-01/lesson-02-meet-the-catalog-app/README.md)
- **Stage 1, Lesson 3:** [Install Docker Engine on Linux from Scratch and Check the containerd Image Store](stages/stage-01/lesson-03-install-docker-engine/README.md)
- **Stage 1, Lesson 4:** [Docker Desktop, VS Code Docker Extension and the CLI: One Workflow, Three Views](stages/stage-01/lesson-04-docker-desktop-vscode-cli/README.md)
- **Stage 2, Lesson 5:** [Run, Inspect and Read Logs from Your First Containers: run, ps, logs and exec](stages/stage-02/lesson-05-run-inspect-read-logs/README.md)
- **Stage 2, Lesson 6:** [Images, Tags, Digests and the Local Image Store: Pulling from Docker Hub](stages/stage-02/lesson-06-images-tags-digests/README.md)
- **Stage 2, Lesson 7:** [Container Lifecycle, Ports, Environment Variables and Resource Limits](stages/stage-02/lesson-07-container-lifecycle-ports-resources/README.md)
- **Stage 3, Lesson 8:** [Write Your First Dockerfile Line by Line: FROM, WORKDIR, COPY, RUN and CMD](stages/stage-03/lesson-08-write-your-first-dockerfile/README.md)
- **Stage 3, Lesson 9:** [Build Context, .dockerignore, Image Layers and the Build Cache](stages/stage-03/lesson-09-build-context-dockerignore-cache/README.md)
- **Stage 3, Lesson 10:** [ENTRYPOINT vs CMD, Shell vs Exec Form, and Signals When a Container Stops](stages/stage-03/lesson-10-entrypoint-cmd-shell-exec-signals/README.md)
- **Stage 3, Lesson 11:** [Multi-Stage Builds: Small, Clean Runtime Images for the Catalog App](stages/stage-03/lesson-11-multi-stage-builds/README.md)
- **Stage 3, Lesson 12:** [BuildKit and Buildx — Build Secrets, Cache Mounts and Multi-Platform Images (2027)](stages/stage-03/lesson-12-buildkit-buildx/README.md)
- **Stage 4, Lesson 13:** [Docker Networks and Container DNS: Bridge, Host, None and User-Defined Networks (2027)](stages/stage-04/lesson-13-docker-networks-dns/README.md)
- **Stage 4, Lesson 14:** [Bind Mounts, Named Volumes and tmpfs: Where Container Data Really Lives (2027)](stages/stage-04/lesson-14-bind-mounts-volumes-tmpfs/README.md)
- **Stage 4, Lesson 15:** [Volumes in Practice: Permissions, Backups, Restore and docker volume Commands (2027)](stages/stage-04/lesson-15-volumes-permissions-backups-restore/README.md)
- **Stage 4, Lesson 16 (Milestone 1):** [Containerize the Catalog App with a DB Volume and Private Network (2027)](stages/stage-04/lesson-16-milestone-1-catalog-app-db-network/README.md)
- **Stage 5, Lesson 17:** [Docker Compose from Scratch: Services, Networks and Volumes in compose.yaml (2027)](stages/stage-05/lesson-17-docker-compose-from-scratch/README.md)
- **Stage 5, Lesson 18:** [Compose Healthchecks, Dependencies, .env Files, Profiles and Overrides](stages/stage-05/lesson-18-compose-healthchecks-env-profiles-overrides/README.md)
- **Stage 5, Lesson 19:** [Compose for Development: Watch Mode, Bind-Mounted Code and Compose Secrets](stages/stage-05/lesson-19-compose-dev-watch-secrets/README.md)
- **Stage 5, Lesson 20:** [Milestone 2 — Run the Catalog + PostgreSQL Stack with Secrets and Healthchecks](stages/stage-05/lesson-20-milestone-2-catalog-secrets-healthchecks/README.md)
- **Stage 6, Lesson 21:** [Container Security: Non-Root Users, Capabilities, Read-Only Root and Isolation](stages/stage-06/lesson-21-container-security-runtime-hardening/README.md)
- **Stage 6, Lesson 22:** [Registries: Tag, Push and Pull Images with Docker Hub and GHCR](stages/stage-06/lesson-22-registries-docker-hub-ghcr/README.md)
- **Stage 6, Lesson 26 (Milestone 3):** [Milestone 3 — Ship a Hardened, Scanned, Signed and Digest-Pinned Catalog Image](stage-06/lesson-26/README.md)
- **Stage 7, Lesson 27:** [Why Kubernetes: From One Docker Host to a Self-Healing Cluster](stage-07/lesson-27/README.md)
- **Stage 7, Lesson 28:** [Kubernetes Architecture: API Server, etcd, Scheduler, Controllers and kubelet](stage-07/lesson-28/README.md)
- **Stage 7, Lesson 29:** [Install kubectl and kind from Scratch and Create a Multi-Node Local Cluster](stage-07/lesson-29/README.md)
- **Stage 7, Lesson 30:** [minikube, k3s and Docker Desktop Kubernetes: Comparing Local Clusters](stage-07/lesson-30/README.md)
- **Stage 7, Lesson 31:** [kubectl Fluency, Namespaces, Labels, API Resources and the Headlamp UI](stage-07/lesson-31/README.md)
- **Stage 7, Lesson 32:** [A Troubleshooting Method: Start from the Symptom and Follow the Evidence](stage-07/lesson-32/README.md)
- **Stage 7, Lesson 33:** [Troubleshooting Drill: kubeconfig, Contexts, Wrong Namespace and kubectl Errors](stage-07/lesson-33/README.md)
- **Stage 8, Lesson 34:** [Pods Explained: YAML Manifests, kubectl apply, describe and the Pod Lifecycle](stage-08/lesson-34/README.md)
- **Stage 8, Lesson 35:** [Multi-Container Pods: Init Containers, Sidecars and Shared Volumes](stage-08/lesson-35/README.md)
- **Stage 8, Lesson 36:** [ReplicaSets and Deployments: Desired State, Self-Healing and Rolling Updates](stage-08/lesson-36/README.md)
- **Stage 8, Lesson 37:** [Jobs, CronJobs, DaemonSets and StatefulSets: Choosing the Right Workload](stage-08/lesson-37/README.md)


## Lesson 47 policy cluster

Lesson 47 uses a separate kind cluster named policy because kindnet on fluency did not enforce NetworkPolicy on this host. The hub and this course do not require a specific CNI. The curriculum pins Cilium v1.20.6 and Calico v3.33.1 as options.

kindnet accepted default deny, but the clients still reached catalog. kindnet logged failures reading /proc/net/netfilter/nfnetlink_queue. This kernel has BPF and nftables, but not CONFIG_IP_SET, CONFIG_VXLAN, CONFIG_GENEVE, or CONFIG_NETFILTER_XT_TARGET_CT. Calico v3.33.1 did not become ready because ipset returned Invalid argument.

Create policy with stage-09/lesson-47/kind-policy.yaml (disableDefaultCNI: true, pod subnet 192.168.0.0/16) and install stage-09/lesson-47/cilium-v1.20.6.yaml. Cilium uses native routing on this single-node cluster, with iptables rule installation and the L7 proxy disabled. Leave the fluency cluster and the Lesson 46 Gateway setup unchanged. Details are in stage-09/lesson-47/SETUP_POLICY_CLUSTER.md.
