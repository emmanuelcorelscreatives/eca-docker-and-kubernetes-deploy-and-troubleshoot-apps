# Commands and Explanations — Docker and Kubernetes 2027

Copy-pasteable command reference for **Docker and Kubernetes 2027: Deploy and Troubleshoot Apps** by **Emmanuel Corels** ([Emmanuel Corels Academy](https://www.emmanuelcorels.com)). Every command includes a line-by-line explanation of what it does and why you run it.

---

## Stage 1 — Docker Foundations and a Real Lab from Scratch

### Lesson 1: Containers vs Virtual Machines — Images, Containers, Registries and Orchestrators

Containers are not lightweight virtual machines—they are regular Linux processes isolated by two kernel features: **namespaces** (what a process can see) and **cgroups** (how much CPU, memory, and I/O a process can use). You can inspect both directly on any Linux machine before installing Docker.

#### 1. Inspect the shared Linux kernel version
```bash
uname -srm
```
- `uname` prints system kernel information.
- `-s` prints the kernel name (`Linux`), `-r` prints the exact kernel release version, and `-m` prints the CPU architecture (`x86_64` or `aarch64`).
- **Why it matters:** Every container running on this host shares this single kernel, whereas every Virtual Machine boots its own separate guest kernel inside a hypervisor.

#### 2. List active Linux kernel namespaces
```bash
lsns
```
- `lsns` (from `util-linux`) reads `/proc` and lists every active namespace on the host: `mnt` (filesystem mount table), `pid` (process IDs), `net` (network interfaces and routing), `uts` (hostname), `ipc` (inter-process communication), `user` (UID/GID mapping), and `cgroup`.
- **Why it matters:** When Docker or containerd starts a container, it creates a fresh set of these exact namespaces so the process sees its own root filesystem, PID 1, hostname, and IP address while still running on the host kernel.

#### 3. Inspect the current process's cgroup v2 hierarchy
```bash
cat /proc/self/cgroup
```
- `/proc/self/cgroup` shows which control group (cgroup) your current shell belongs to.
- On modern Linux (cgroup v2 unified hierarchy), you see `0::/...` pointing to the cgroup path under `/sys/fs/cgroup`.
- **Why it matters:** cgroups enforce hard resource ceilings (`memory.max`, `cpu.max`, `pids.max`) so one runaway container cannot starve the host or neighboring containers.

#### 4. Inspect cgroup v2 controllers available on the host
```bash
cat /sys/fs/cgroup/cgroup.controllers
```
- Lists the kernel resource controllers enabled at the root cgroup (typically `cpuset`, `cpu`, `io`, `memory`, `hugetlb`, `pids`, `rdma`).
- **Why it matters:** Every `--memory` and `--cpus` flag you pass to `docker run` (and every `resources.limits` field you write in a Kubernetes Pod spec) translates directly into files managed by these kernel controllers.

#### 5. Inspect host memory and CPU capacity
```bash
nproc && free -h
```
- `nproc` prints the number of logical CPU cores available to the kernel.
- `free -h` prints total, used, and available RAM in human-readable units.
- **Why it matters:** Unlike VMs—which pre-allocate a fixed chunk of RAM per guest OS—containers share host memory dynamically up to their cgroup limits, letting you pack far higher density on the same hardware.

#### 6. Inspect the host network interfaces
```bash
ip -brief link show
```
- `ip -brief link show` prints a compact one-line summary of each network interface (`lo`, `eth0`, bridge interfaces, etc.) and its link state.
- **Why it matters:** Each container gets its own virtual network namespace (`net`) connected to a host bridge via a `veth` pair—without emulating virtual NIC hardware like a VM hypervisor does.
