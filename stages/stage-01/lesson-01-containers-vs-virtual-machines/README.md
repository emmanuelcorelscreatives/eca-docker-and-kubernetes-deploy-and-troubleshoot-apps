# Stage 1 · Lesson 1: Containers vs Virtual Machines — Images, Containers, Registries and Orchestrators

**Course:** Docker and Kubernetes 2027: Deploy and Troubleshoot Apps
**Instructor:** Emmanuel Corels · Emmanuel Corels Academy

## What You Learn in This Lesson

1. **Why "it works on my machine" happens** — mismatched runtimes, system libraries, OS packages, and environment variables between development, staging, and production.
2. **Virtual Machines vs Containers (Architecture Comparison)** — how a hypervisor (Type 1 / Type 2) virtualizes hardware and boots a full guest OS + guest kernel per VM, versus how a container runtime (`containerd` / `runc`) isolates regular Linux processes on one shared host kernel using **namespaces** and **cgroups**.
3. **Live Linux Kernel Proof** — inspecting the exact kernel primitives (`uname -srm`, `lsns`, `/proc/self/cgroup`, `/sys/fs/cgroup/cgroup.controllers`, `nproc && free -h`, `ip -brief link show`) that make containers work before Docker is even installed.
4. **The Four Core Building Blocks:**
   - **Image** — an immutable, layered OCI filesystem + config blueprint (like a read-only class or recipe).
   - **Container** — a live, running process instance created from an image with a thin writable layer on top (like an object or a cooked meal).
   - **Registry** — a versioned distribution service for storing and pulling images by repository, tag, and immutable SHA-256 digest (e.g., Docker Hub, GitHub Container Registry, private registries).
   - **Orchestrator** — a control plane (Kubernetes 1.38) that schedules, heals, scales, and rolls out containers across multiple machines.
5. **When to Choose VMs vs Containers (and Using Both Together)** — strong kernel-level multi-tenant isolation or mixed OS kernels (VMs) vs fast startup, high density, and immutable deployments (containers)—and why production Kubernetes clusters routinely run containers *inside* cloud VMs.

## Quick Comparison: Virtual Machines vs Containers

| Dimension | Virtual Machine | Container |
|---|---|---|
| **Isolation layer** | Hardware virtualization (Hypervisor) | OS-level process isolation (Linux namespaces + cgroups) |
| **Kernel** | Dedicated guest kernel per VM | Shared host Linux kernel |
| **Startup time** | Seconds to minutes (full OS boot) | Milliseconds to ~1 second (process start) |
| **Disk footprint** | Gigabytes (full OS image) | Tens of megabytes (app + minimal userland layers) |
| **Memory overhead** | Fixed pre-allocated RAM per guest OS | Shared host RAM bounded by cgroup limits |
| **Best for** | Mixed OS kernels, strict multi-tenant boundaries | Fast CI/CD, microservices, high-density cloud workloads |

## Commands Used in This Lesson

See [**COMMANDS_AND_EXPLANATIONS.md**](../../../COMMANDS_AND_EXPLANATIONS.md#lesson-1-containers-vs-virtual-machines--images-containers-registries-and-orchestrators) for every command with line-by-line explanations.

## Lesson Resources

- [Lesson 1 Cheat Sheet (PDF)](Lesson_01_Cheat_Sheet.pdf)
