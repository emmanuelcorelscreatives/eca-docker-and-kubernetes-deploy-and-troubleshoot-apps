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


### Lesson 2: Meet the Catalog App — The Project We Package, Deploy, Break and Repair

Lesson 2 reads the Catalog Python web application before any Dockerfile or Kubernetes manifest. The app lives in `app/` and is backed by PostgreSQL in containers, with an explicit SQLite adapter for offline tests. Download the course repository from the Udemy resources and work from the repository root.

#### 1. Inspect the repository layout
```bash
ls -la
ls -la app bin tests
```
- `app/` holds `server.py`, `store.py`, and `records.py`.
- `bin/` holds the seed helpers, and `tests/` holds the 12 automated tests.
- **Why it matters:** You should know which file owns HTTP handling, which file owns storage, and which file seeds fixtures before you package the app.

#### 2. Failure first: default PostgreSQL boot without a password file
```bash
timeout 3 python3 -m app.server
```
- With no environment variables, the app expects PostgreSQL and `DB_PASSWORD_FILE`.
- It prints `listening on port 8080` and `datastore initialization unavailable; retrying`.
- **Why it matters:** The process stays alive and retries instead of crashing or printing connection secrets.

#### 3. Failure first: SQLite refuses an in-memory database
```bash
DB_BACKEND=sqlite python3 -c "from app.store import Store; Store()"
```
- This raises `ValueError: SQLite requires an explicit persistent test file`.
- **Why it matters:** Even the offline test adapter refuses silent in-memory data loss.

#### 4. Read the server, store, and seed modules line by line
```bash
nl -ba app/server.py | sed -n '1,65p'
nl -ba app/server.py | sed -n '66,127p'
nl -ba app/store.py | sed -n '1,75p'
cat requirements.txt
nl -ba app/records.py | sed -n '1,25p'
```
- `nl -ba` numbers every line, and `sed -n` prints only the requested range.
- `app/server.py` separates `/health/live`, `/health/startup`, and `/health/ready`, validates PUT bodies, and drains on SIGTERM.
- `app/store.py` reads the database password from `DB_PASSWORD_FILE` and uses `pg_advisory_xact_lock(808001)` so two replicas can boot together.
- `requirements.txt` has one runtime dependency: `psycopg[binary]==3.2.9`.
- **Why it matters:** Scoped line ranges keep a walkthrough readable and match the lines named in the lesson.

#### 5. Run the Catalog app locally on SQLite
```bash
DB_BACKEND=sqlite SQLITE_PATH=/tmp/catalog_l2.db APP_PORT=18082 python3 -m app.server
```
- The server prints `listening on port 18082`.
- **Why it matters:** SQLite lets you exercise the HTTP API before Docker and PostgreSQL are installed in Lesson 3.

#### 6. Check the three health probes and the root path
```bash
curl -sS -w " [HTTP %{http_code}]\n" http://127.0.0.1:18082/health/live
curl -sS -w " [HTTP %{http_code}]\n" http://127.0.0.1:18082/health/startup
curl -sS -w " [HTTP %{http_code}]\n" http://127.0.0.1:18082/health/ready
curl -sS -w " [HTTP %{http_code}]\n" http://127.0.0.1:18082/
```
- Before seeding, the verified responses are `live [HTTP 200]`, `started [HTTP 200]`, `ready [HTTP 200]`, and `{"title": "Catalog", "sample": null} [HTTP 200]`.
- **Why it matters:** Liveness, startup, and readiness are separate so a database blip does not look like a dead process.

#### 7. Seed the fixtures and read the root path again
```bash
DB_BACKEND=sqlite SQLITE_PATH=/tmp/catalog_l2.db python3 -m app.records seed
curl -sS -w " [HTTP %{http_code}]\n" http://127.0.0.1:18082/
```
- Seed prints `seed verified: Milestone 2 sample; release-sentinel-v1`.
- The root path then returns `{"title": "Catalog", "sample": "Milestone 2 sample"} [HTTP 200]`.
- **Why it matters:** Seeding is idempotent and does not overwrite records that already exist.

#### 8. Pause and predict, then verify the defensive PUT responses
```bash
curl -sS -X PUT -H "Content-Type: application/json" -d "hello" -w " [HTTP %{http_code}]\n" http://127.0.0.1:18082/records/lesson-02
curl -sS -X PUT -H "Content-Type: text/plain" -d "hello" -w " [HTTP %{http_code}]\n" http://127.0.0.1:18082/records/bad.key
curl -sS -X PUT -H "Content-Type: text/plain" -d "Catalog app verified locally" -w " [HTTP %{http_code}]\n" http://127.0.0.1:18082/records/lesson-02
curl -sS -w " [HTTP %{http_code}]\n" http://127.0.0.1:18082/records/lesson-02
```
- JSON content type returns `use text/plain [HTTP 415]`.
- A key containing a dot returns `invalid record [HTTP 400]`.
- A valid PUT returns `stored [HTTP 200]`, and the following GET returns `Catalog app verified locally [HTTP 200]`.
- **Why it matters:** The server rejects bad input with a specific status instead of storing it.

#### 9. Stop cleanly and run the test suite
```bash
kill -TERM <server-pid>
python3 -m unittest discover -s tests -v
```
- SIGTERM starts graceful draining so active requests can finish.
- The suite runs 12 tests and prints `OK`.
- **Why it matters:** The tests cover probes, draining, concurrent writes, secret-file loading, and the advisory lock.
