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


### Lesson 3: Install Docker Engine on Linux from Scratch and Check the containerd Image Store

Lesson 3 starts on a Debian 13 machine with no Docker installed. It adds Docker's official apt repository, installs Docker Engine 29.10.2, starts the daemon, proves the engine with hello-world, and checks that the containerd image store is active. Download the course repository from the Udemy resources and work from the repository root.

#### 1. Failure first: docker is not installed
```bash
command -v docker
docker version
cat /etc/os-release
apt-cache policy docker.io
```
- `command -v docker` prints nothing, and `docker version` prints `docker: command not found`.
- This lab is Debian GNU/Linux 13 (trixie). Debian's own `docker.io` candidate is 26.1.5, not the Docker Engine 29 line used in this course.
- **Why it matters:** Installing the distribution package by habit can land on an older engine whose builds, plugins, and image layout do not match the rest of the course.

#### 2. Add Docker's signing key and apt repository
```bash
sudo apt update
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
gpg --show-keys --with-fingerprint /etc/apt/keyrings/docker.asc
sudo tee /etc/apt/sources.list.d/docker.sources >/dev/null <<'EOF'
Types: deb
URIs: https://download.docker.com/linux/debian
Suites: trixie
Components: stable
Architectures: amd64
Signed-By: /etc/apt/keyrings/docker.asc
EOF
cat /etc/apt/sources.list.d/docker.sources
sudo apt update
apt-cache policy docker-ce
```
- The key identity is Docker Release (CE deb), and the fingerprint ends in `0EBF CD88`.
- `docker.sources` uses the deb822 fields Types, URIs, Suites, Components, Architectures, and Signed-By.
- After the repository update, `apt-cache policy docker-ce` shows candidate `5:29.10.2-1~debian.13~trixie` from `https://download.docker.com/linux/debian`.
- **Why it matters:** The fingerprint tells you the signing key belongs to Docker, and the candidate line tells you apt will install Docker Engine from Docker's repository rather than Debian's `docker.io` package.

#### 3. Install Docker Engine 29.10.2 and the companion packages
```bash
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
dpkg -l docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
docker --version
```
- `docker-ce` is the daemon, `docker-ce-cli` is the docker command, and `containerd.io` is the runtime Docker talks to.
- `docker-buildx-plugin` adds BuildKit builds, and `docker-compose-plugin` adds `docker compose`.
- `dpkg -l` lists docker-ce and docker-ce-cli at 29.10.2, and containerd.io at 2.4.3. `docker --version` prints `Docker version 29.10.2`.
- This lab has no running systemd, so the package cannot start the service. That is expected here.
- **Why it matters:** The engine, the client, the runtime, and the plugins are separate packages, and you should confirm the versions you actually installed.

#### 4. Start the daemon and read docker version
```bash
systemctl is-system-running
sudo dockerd > /tmp/dockerd-l3.log 2>&1 &
sleep 3
sudo docker version
```
- `systemctl is-system-running` prints `offline` because this lab does not run systemd as process one.
- On a normal Debian virtual machine, start and enable the service with `sudo systemctl enable --now docker`.
- `sudo docker version` shows client and server Docker Engine Community 29.10.2, with containerd 2.4.3 and runc 1.5.3 under the server section.
- **Why it matters:** A client section without a server section means the docker command did not reach a running daemon.

#### 5. Permission denied, then hello-world
```bash
docker ps
sudo docker ps
sudo docker run --rm hello-world
```
- Without sudo, `docker ps` fails with `permission denied while trying to connect to the Docker API at unix:///var/run/docker.sock`.
- `sudo docker ps` succeeds and shows an empty container list.
- `sudo docker run --rm hello-world` reports that the image is not present locally, pulls `hello-world`, and prints `Hello from Docker!`.
- **Why it matters:** Permission denied on the socket is a permission problem, not a broken install. hello-world proves the client, daemon, pull, and container output path.

#### 6. Reveal the containerd image store
```bash
sudo docker info -f '{{ .Driver }}'
sudo docker info -f '{{ .DriverStatus }}'
sudo docker images
sudo ctr -a /var/run/docker/containerd/containerd.sock -n moby images ls
```
- `Driver` prints `overlayfs`. That name alone is not the whole story.
- `DriverStatus` prints `driver-type io.containerd.snapshotter.v1`, which is the proof that this fresh install uses the containerd image store.
- `docker images` lists `hello-world:latest` with disk usage and content size columns.
- `ctr` against Docker's containerd socket, in the `moby` namespace, lists `docker.io/library/hello-world:latest` as an OCI image index.
- **Why it matters:** Fresh Docker Engine 29 installs default to the containerd image store, and DriverStatus is the documented check.


### Lesson 4: Docker Desktop, VS Code Docker Extension and the CLI: One Workflow, Three Views

Lesson 4 shows that Docker Desktop, the Visual Studio Code Container Tools extension, and the Docker CLI are three clients of one Docker Engine. The active Docker Context decides which engine endpoint every client talks to. Work from the course repository root.

#### 1. Failure first: a broken Docker Context
```bash
sudo docker context ls
sudo docker context inspect default --format '{{.Name}} -> {{.Endpoints.docker.Host}}'
ls -la /var/run/docker.sock
sudo docker context create broken-demo --docker "host=unix:///tmp/missing-docker.sock"
sudo docker context ls
sudo docker --context broken-demo ps
sudo docker context rm broken-demo
```
- `docker context ls` shows `default *` pointing at `unix:///var/run/docker.sock`.
- `docker context inspect default` prints `default -> unix:///var/run/docker.sock`.
- The socket is `srw-rw----` and owned by `root` and the `docker` group.
- `sudo docker --context broken-demo ps` fails with `failed to connect to the docker API at unix:///tmp/missing-docker.sock` and `no such file or directory`.
- **Why it matters:** The engine can be healthy while a client is pointed at the wrong context. Check `docker context ls` before assuming a container disappeared.

#### 2. Read the files the editor extension uses
```bash
nl -ba Dockerfile | sed -n '1,10p'
nl -ba compose.yaml | sed -n '1,28p'
```
- The Dockerfile starts from `python:3.13-slim-bookworm`, sets `WORKDIR /app`, installs requirements, copies the app as user `10001`, exposes `8080`, and starts `python -m app.server`.
- `compose.yaml` names the project, builds the app service, publishes port 8080 on localhost, mounts a secret file, defines a healthcheck, and waits for postgres to be healthy.
- **Why it matters:** Visual Studio Code Container Tools reads these files for highlighting, hover help, and build or compose actions. It does not replace them.

#### 3. Map the GUI panels to CLI commands
```bash
sudo docker run -d --name catalog-preview -p 18080:80 nginx:alpine
curl -sI http://127.0.0.1:18080 | head -n 5
sudo docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
sudo docker images --format 'table {{.Repository}}\t{{.Tag}}\t{{.ID}}\t{{.Size}}'
sudo docker inspect --format 'Status={{.State.Status}} PID={{.State.Pid}} IP={{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' catalog-preview
sudo docker logs --tail 5 catalog-preview
sudo docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}' catalog-preview
sudo docker rm -f catalog-preview
```
- `curl -sI` returns `HTTP/1.1 200 OK` from nginx.
- `docker ps` is the Containers view, `docker images` is the Images view, `docker inspect` is the Inspect panel, `docker logs` is the Logs view, and `docker stats --no-stream` is the Stats chart.
- **Why it matters:** Every column in Docker Desktop and every node in the VS Code sidebar comes from the same engine API the CLI calls.

#### 4. Prove one shared lifecycle
```bash
sudo docker run -d --name catalog-lifecycle -p 18081:80 nginx:alpine
sudo docker ps --filter name=catalog-lifecycle --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
sudo docker stop catalog-lifecycle
sudo docker ps -a --filter name=catalog-lifecycle --format 'table {{.Names}}\t{{.Status}}'
sudo docker rm catalog-lifecycle
sudo docker ps -a --filter name=catalog-lifecycle
```
- After `docker stop`, `docker ps -a` reports `Exited (0)`. The stopped container remains until it is removed.
- After `docker rm`, the same filter returns an empty table.
- **Why it matters:** Starting a container in the CLI and stopping it from Docker Desktop or VS Code changes one shared engine state. The tools do not keep separate container lists.

---

### Lesson 5 — Run, Inspect and Read Logs from Your First Containers: `run`, `ps`, `logs` and `exec`

Stage 2 opens with the four daily Docker CLI commands (`run`, `ps`, `logs`, `exec`) plus formatted `docker inspect`, verified on Docker Engine 29.10.2.

#### 1. Start a detached container, publish a port, and verify host processes
```bash
sudo docker run -d --name web-live -p 18081:80 nginx:alpine
sudo docker ps --filter name=web-live --format 'table {{.ID}}\t{{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
curl -sI http://127.0.0.1:18081 | head -n 5
sudo docker top web-live
```
- `-d` runs detached in the background, `--name` assigns a readable name, and `-p 18081:80` maps host port `18081` to container port `80`.
- `curl -sI` returns `HTTP/1.1 200 OK` from `nginx/1.31.11`.
- `docker top web-live` shows the nginx master and worker processes running directly on the host Linux kernel inside container namespaces.

#### 2. The vanishing container triage loop (`ps -a`, `logs`, `inspect`)
```bash
sudo docker run -d --name catalog-broken nginx:alpine sh -c "echo 'FATAL: DATABASE_URL is not set' >&2; exit 1"
sudo docker ps --filter name=catalog-broken --format 'table {{.Names}}\t{{.Status}}'
sudo docker ps -a --filter name=catalog-broken --format 'table {{.Names}}\t{{.Status}}\t{{.Image}}'
sudo docker logs --timestamps catalog-broken
sudo docker inspect catalog-broken --format 'Status={{.State.Status}} ExitCode={{.State.ExitCode}} Started={{.State.StartedAt}}'
sudo docker rm catalog-broken
```
- Plain `docker ps` only lists running containers, so an immediately exited container disappears from the default list.
- `docker ps -a` reveals `Exited (1)`, `docker logs --timestamps` prints `FATAL: DATABASE_URL is not set` from `stderr`, and `docker inspect --format` extracts structured state in one line.

#### 3. Read live logs, inspect metadata, and step inside with `docker exec`
```bash
sudo docker run -d --name web-inspect -p 18082:80 nginx:alpine
curl -s http://127.0.0.1:18082/healthz -o /dev/null -w "HTTP %{http_code}\n"
curl -s http://127.0.0.1:18082/ -o /dev/null -w "HTTP %{http_code}\n"
sudo docker logs --tail 8 --timestamps web-inspect
sudo docker inspect web-inspect --format 'IP={{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}} RestartPolicy={{.HostConfig.RestartPolicy.Name}} Pid={{.State.Pid}}'
sudo docker exec web-inspect nginx -v
sudo docker exec web-inspect sh -c "hostname && id && ls -la /usr/share/nginx/html"
sudo docker exec web-inspect sh -c "nl -ba /etc/nginx/conf.d/default.conf | sed -n '1,14p'"
```
- `docker logs --tail 8 --timestamps` shows both the `404` error from `stderr` and the `200` access line from `stdout` in chronological order.
- `docker exec` runs diagnostic commands inside an already running container without restarting it. Keep `exec` read-only in production.

#### 4. One-off `--rm` checks, graceful `stop`, and clean `rm`
```bash
sudo docker run --rm nginx:alpine nginx -t
sudo docker stop web-live web-inspect
sudo docker ps -a --filter name=web- --format 'table {{.Names}}\t{{.Status}}'
sudo docker rm web-live web-inspect
sudo docker ps -a --filter name=web- --format 'table {{.Names}}\t{{.Status}}'
```
- `--rm` automatically removes a one-off container the moment it exits.
- `docker stop` sends `SIGTERM` for a graceful `Exited (0)` shutdown, and `docker rm` removes the stopped container's writable layer.

---

## Lesson 6: Images, Tags, Digests and the Local Image Store — Pulling from Docker Hub

### 1. Pull Official Images and Read Digests
```bash
sudo docker pull alpine:3.20
sudo docker pull alpine:3.21
sudo docker images --digests --format 'table {{.Repository}}\t{{.Tag}}\t{{.Digest}}\t{{.ID}}\t{{.Size}}'
```
- `docker pull alpine:3.20` expands `alpine` to `docker.io/library/alpine:3.20`, downloads compressed read-only layers, and prints the manifest `SHA-256` digest.
- `docker images --digests` displays `REPOSITORY`, `TAG`, `DIGEST`, `IMAGE ID`, and `SIZE`. The 12-character Image ID matches the opening hex characters of the digest.

### 2. Troubleshoot Missing Tags and Image-in-Use Conflicts
```bash
sudo docker pull nginx:9.99-missing
sudo docker run --name img-lock-demo alpine:3.20 echo 'done'
sudo docker rmi alpine:3.20
sudo docker ps -a --filter ancestor=alpine:3.20 --format 'table {{.ID}}\t{{.Names}}\t{{.Image}}\t{{.Status}}'
sudo docker rm img-lock-demo
sudo docker rmi alpine:3.20
```
- A nonexistent tag fails immediately with `not found` because tags are exact lookup keys in the registry.
- Even an exited container still locks its referenced read-only image layers. Always locate stopped containers with `docker ps -a --filter ancestor=<image>`, remove them with `docker rm`, and then run `docker rmi` cleanly rather than forcing blindly.

### 3. Inspect Multi-Layer History, Raw Metadata, Digest Pinning & Tag Aliases
```bash
sudo docker image history nginx:alpine --format 'table {{.ID}}\t{{.Size}}\t{{.CreatedBy}}'
sudo docker image inspect alpine:3.21 --format 'Arch={{.Architecture}} OS={{.Os}} Layers={{len .RootFS.Layers}}'
sudo docker image inspect alpine:3.21 > /tmp/alpine_inspect.json && nl -ba /tmp/alpine_inspect.json | sed -n '1,18p'
sudo docker pull alpine@sha256:bc21487101ae47172509130ee1092cc273a831968d64b617776d1f69c81e42ab
sudo docker tag alpine:3.21 catalog-base:v1
```
- `docker image history` separates `0B` metadata instructions (`ENV`, `CMD`) from actual filesystem layers.
- Pulling by `repository@sha256:...` pins deployments to exact cryptographic bytes across dev, CI, and production.
- `docker tag` creates a zero-byte alias pointing to the exact same content-addressed Image ID.

### 4. Audit Disk Usage and Prune Orphaned Layers
```bash
sudo docker system df
sudo docker rmi catalog-base:v1
sudo docker image prune -f
sudo docker system df
```
- `docker system df` reports `TOTAL`, `ACTIVE`, `SIZE`, and `RECLAIMABLE` space across Images, Containers, Local Volumes, and Build Cache.
- Removing an alias (`catalog-base:v1`) prints `Untagged` only while another tag (`alpine:3.21`) still references the same Image ID.
- `docker image prune -f` sweeps dangling untagged layers left behind by rebuilds.

---

## Lesson 7: Container Lifecycle, Ports, Environment Variables and Resource Limits (Stage 2 Finale)

### 1. Container Lifecycle & Safe Port Publishing
```bash
sudo docker run -d --name api-demo -p 127.0.0.1:18086:80 nginx:alpine
sudo docker port api-demo
curl -sI http://127.0.0.1:18086 | head -n 5
sudo docker pause api-demo
sudo docker ps --filter name=api-demo --format 'table {{.Names}}\t{{.Status}}'
sudo docker unpause api-demo
sudo docker stop -t 2 api-demo
sudo docker start api-demo
```
- Prefixing `127.0.0.1:` binds the published host port strictly to the local loopback interface instead of all network interfaces.
- `docker pause` freezes processes in memory (`Up ... (Paused)`), while `docker stop -t 2` sends `SIGTERM` and waits 2 seconds before `SIGKILL`.

### 2. Troubleshoot Port Conflicts & Kernel OOMKilled (Exit Code 137)
```bash
sudo docker run -d --name api-clash -p 127.0.0.1:18086:80 nginx:alpine
sudo docker run --name oom-demo --memory 32m --memory-swap 32m alpine:3.21 sh -c 'head -c 60m /dev/zero | tail'
sudo docker inspect oom-demo --format 'Status={{.State.Status}} ExitCode={{.State.ExitCode}} OOMKilled={{.State.OOMKilled}}'
```
- Binding a second container to an already-used host IP/port fails immediately with `port is already allocated`.
- `ExitCode=137` (`128 + 9`) with `OOMKilled=true` proves the Linux kernel out-of-memory killer terminated the container for exceeding its cgroup memory cap.

### 3. Env Files, Inline Overrides, Restart Policies & Cgroup Limits
```bash
printf 'APP_ENV=staging\nLOG_LEVEL=info\nCATALOG_PORT=8080\n' > /tmp/catalog.env
nl -ba /tmp/catalog.env | sed -n '1,10p'
sudo docker run --rm --env-file /tmp/catalog.env -e APP_ENV=production alpine:3.21 sh -c 'env | grep -E "^(APP_ENV|LOG_LEVEL|CATALOG_PORT)=" | sort'
sudo docker run -d --name worker-policy --restart unless-stopped --cpus 0.5 --memory 128m nginx:alpine
sudo docker inspect worker-policy --format 'Restart={{.HostConfig.RestartPolicy.Name}} Memory={{.HostConfig.Memory}} NanoCpus={{.HostConfig.NanoCpus}}'
```
- Inline `-e` flags always override matching keys loaded from `--env-file`.
- `--memory 128m` sets `HostConfig.Memory=134217728` bytes and `--cpus 0.5` sets `HostConfig.NanoCpus=500000000`.

### 4. Live Monitoring with `docker stats` & Stage 2 Finale Mini-Challenge
```bash
sudo docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}'
sudo docker rm -f api-demo oom-demo worker-policy
```
- **Stage 2 Finale Mini-Challenge:** Create an env file with `ENV_NAME=lab`, run `nginx:alpine` named `stage2-lab` bound to `127.0.0.1:18090:80` with `--env-file`, `--memory 64m`, `--cpus 0.5`, and `--restart unless-stopped`, confirm HTTP 200 via `curl`, verify the `64MiB` limit in `docker stats --no-stream` and `HostConfig.Memory` via `docker inspect`, then remove it cleanly.

---

## Lesson 8: Write Your First Dockerfile Line by Line: FROM, WORKDIR, COPY, RUN and CMD (Stage 3 Opener)

### 1. Inspect the Catalog App Dockerfile and Build with BuildKit
```bash
nl -ba Dockerfile | sed -n '1,12p'
nl -ba requirements.txt | sed -n '1,10p'
sudo docker build -t catalog-app:v1 .
sudo docker images catalog-app --format 'table {{.Repository}}\t{{.Tag}}\t{{.ID}}\t{{.Size}}'
```
- `FROM python:3.13-slim-bookworm` pins a compact base runtime; `ENV` disables `.pyc` files and enables unbuffered logs.
- `WORKDIR /app` creates and enters `/app`; `COPY requirements.txt ./` + `RUN pip install --no-cache-dir -r requirements.txt` bakes dependencies before copying fast-changing source code so BuildKit reuses the cached dependency layer.
- `USER 10001:10001` drops root privileges, `EXPOSE 8080` documents the listening port, and `CMD ["python", "-m", "app.server"]` launches Python directly as PID 1 in JSON exec form.

### 2. Troubleshoot COPY Build-Context Errors & Missing WORKDIR
```bash
sudo docker build -f /tmp/Dockerfile.badcopy -t catalog-badcopy:v1 .
sudo docker build -f /tmp/Dockerfile.noworkdir -t catalog-broken:v1 .
sudo docker run --rm catalog-broken:v1
sudo docker run --rm -w /srv/catalog catalog-broken:v1 python -c "import app.server; print('WORKDIR fixed: module loaded!')"
```
- `COPY` always reads from the local build context (`.`); a missing file fails immediately with `not found`.
- Omitting `WORKDIR` starts `CMD` in `/`, causing `ModuleNotFoundError: No module named 'app'` even when files exist inside `/srv/catalog/app`.

### 3. Run, Verify and Trace Layers in `docker image history`
```bash
sudo docker run -d --name catalog-v1 -p 127.0.0.1:18088:8080 catalog-app:v1
sudo docker ps --filter name=catalog-v1 --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
curl -sS http://127.0.0.1:18088/healthz
sudo docker logs --tail 8 catalog-v1
sudo docker exec catalog-v1 sh -c 'pwd && id && ls -la /app'
sudo docker image history catalog-app:v1 --format 'table {{.ID}}\t{{.Size}}\t{{.CreatedBy}}' | head -n 11
sudo docker rm -f catalog-v1 && sudo docker rmi catalog-broken:v1
```
- `docker exec` confirms `pwd` is `/app` and `id` is `uid=10001 gid=10001`.
- `docker image history` maps every Dockerfile instruction 1-to-1 to its exact filesystem or metadata layer.

### Lesson 9: Build Context, .dockerignore, Image Layers and the Build Cache

Every `docker build` starts by streaming the **build context** (the trailing `.`) to BuildKit. Without a `.dockerignore` file, local clutter and secrets (`.env`, `.git`, `.venv`, local backups) bloat both the context transfer and the final image. Furthermore, because BuildKit chains each layer's cache hash to its parent layer, copying all files before installing dependencies invalidates the package-install cache on every single code edit.

#### 1. Check local project folder size before building
```bash
du -sh . .env scratch app bin requirements.txt
```
- `du -sh` prints a human-readable summary (`-s` summary, `-h` human-readable) of each path.
- **Why it matters:** Anything in this directory tree that is not excluded by `.dockerignore` gets streamed to BuildKit when you pass `.` as the build context.

#### 2. Failure-first: build without `.dockerignore` and inspect leaked files
```bash
docker build --no-cache --progress=plain -f Dockerfile.bad-cache -t catalog-bad:v1 .
docker run --rm catalog-bad:v1 ls -la /app /app/scratch
```
- `--no-cache` forces BuildKit to execute every step fresh; `--progress=plain` prints the exact `transferring context:` byte count (e.g., `125.88MB`).
- `docker run --rm catalog-bad:v1 ls -la /app /app/scratch` proves `.env` and the 120 MB backup were baked into the `326MB` image.

#### 3. Add a production `.dockerignore` and verify context drops to bytes
```bash
cat .dockerignore
docker build --no-cache --progress=plain -f Dockerfile.bad-cache -t catalog-bad:v2 .
docker run --rm catalog-bad:v2 ls -la /app
```
- Excludes `.git`, `.venv`, `.env`, `.secrets`, `__pycache__`, `*.sqlite*`, `tests`, `docs`, and `scratch` before BuildKit ever receives them.
- **Why it matters:** Context transfer drops from `125.88MB` to `734B`, image size drops from `326MB` to `200MB`, and `.env` never enters the image.

#### 4. Inspect read-only image layers and compare image sizes
```bash
docker image history catalog-good:v1
docker images --format "table {{.Repository}}:{{.Tag}}\t{{.Size}}" | grep -E "REPOSITORY|catalog-"
```
- `docker image history` lists every layer from top (newest) to bottom (base image), showing each instruction's exact disk footprint (`COPY requirements.txt` 12.3 kB, `RUN pip install` 14.4 MB, `COPY app` 53.2 kB, `COPY bin` 20.5 kB).

#### 5. Benchmark cache miss (`COPY . .` first) vs instant `CACHED` rebuild (`COPY requirements.txt` first)
```bash
echo "# edit 1" >> app/server.py && docker build --progress=plain -f Dockerfile.bad-cache -t catalog-bad:v2 .
echo "# edit 2" >> app/server.py && docker build --progress=plain -f Dockerfile -t catalog-good:v1 .
```
- In `Dockerfile.bad-cache`, editing one comment in `app/server.py` invalidates `COPY . .` and forces `RUN pip install` to re-run from scratch.
- In the Lesson 8 `Dockerfile`, `COPY requirements.txt ./` and `RUN pip install` both print `CACHED`, so only `COPY app` and `COPY bin` run and the rebuild finishes in `0.1s`.

### Lesson 10: ENTRYPOINT vs CMD, Shell vs Exec Form, and Signals When a Container Stops

How you write `ENTRYPOINT` and `CMD` decides which process becomes **PID 1** inside your container — and PID 1 is the only process that receives `SIGTERM` when Docker or Kubernetes stops the container. Shell form silently wraps your command in `/bin/sh -c`, which ignores `SIGTERM` and causes a 10-second hang followed by `SIGKILL` (**exit code 137**). JSON exec form puts your runtime directly at PID 1 so it drains cleanly in milliseconds (**exit code 0**).

#### 1. Inspect shell form, exec form, and ENTRYPOINT + CMD in image metadata
```bash
docker inspect --format 'shell: Entrypoint={{json .Config.Entrypoint}} Cmd={{json .Config.Cmd}}' catalog-shell:v1
docker inspect --format 'exec:  Entrypoint={{json .Config.Entrypoint}} Cmd={{json .Config.Cmd}}' catalog-exec:v1
docker inspect --format 'ep:    Entrypoint={{json .Config.Entrypoint}} Cmd={{json .Config.Cmd}}' catalog-ep:v1
```
- Shell-form `CMD python -m app.server` becomes `["/bin/sh","-c","python -m app.server"]`.
- Exec-form `CMD ["python","-m","app.server"]` launches Python directly with no shell wrapper.
- Combined `ENTRYPOINT ["python","-m"]` + `CMD ["app.server"]` concatenates both JSON arrays at startup.

#### 2. Failure-first: shell-form CMD hangs 10s on `docker stop` and exits 137
```bash
docker run -d --name cat-shell catalog-shell:v1
docker exec cat-shell sh -c 'for p in 1 7; do [ -r /proc/$p/cmdline ] && printf "PID %s: %s\n" "$p" "$(tr "\0" " " < /proc/$p/cmdline)"; done'
time docker stop cat-shell
docker inspect --format 'cat-shell ExitCode={{.State.ExitCode}}' cat-shell
```
- PID 1 is `/bin/sh -c python -m app.server` and Python sits at PID 7.
- `docker stop` waits the full 10-second grace period (~10.06s), escalates to `SIGKILL` (signal 9), and records `ExitCode=137` (`128 + 9`).

#### 3. Fix: JSON exec form puts Python at PID 1 for instant graceful shutdown (exit 0)
```bash
docker run -d --name cat-exec catalog-exec:v1
docker exec cat-exec sh -c 'printf "PID 1: %s\n" "$(tr "\0" " " < /proc/1/cmdline)"'
time docker stop cat-exec
docker inspect --format 'cat-exec ExitCode={{.State.ExitCode}}' cat-exec
```
- Python owns PID 1, catches `SIGTERM` (signal 15) in `app/server.py`, drains cleanly in ~0.14s, and exits with `ExitCode=0` (apps without a custom handler exit `143` = `128 + 15`).

#### 4. Tune the grace period with `--timeout` / `--time`
```bash
docker run -d --name cat-shell-t2 catalog-shell:v1
time docker stop --time 2 cat-shell-t2
docker inspect --format 'cat-shell-t2 ExitCode={{.State.ExitCode}}' cat-shell-t2
```
- Cuts the wait from 10s to 2s (Docker 29 recommends `--timeout 2`), but still exits `137` because shell-form PID 1 ignores `SIGTERM`.

#### 5. Override CMD vs override ENTRYPOINT at `docker run`
```bash
docker run --rm catalog-ep:v1 platform
docker run --rm --entrypoint id catalog-ep:v1
```
- Trailing arguments (`platform`) replace only `CMD`, running `python -m platform`.
- `--entrypoint id` replaces `ENTRYPOINT` itself, printing `uid=10001 gid=10001`.

---

## Lesson 11: Multi-Stage Builds — Small, Clean Runtime Images for the Catalog App

**Goal:** Split the Catalog App into a named `builder` stage (with `gcc` and `libc6-dev`) and a slim, non-root `runtime` stage (`appuser`, UID `10001`), diagnose a real `ModuleNotFoundError` crash when `/opt/venv` is not copied across stages, shrink the final image from **328MB** to **135MB (-59%)**, and target the `builder` stage directly for CI with `--target`.

### 1. Build and inspect the single-stage baseline (carries `gcc` in production)
```bash
docker build -f Dockerfile.single -t catalog-single:v1 .
docker images --format "table {{.Repository}}:{{.Tag}}\t{{.Size}}" | grep -E "REPOSITORY|catalog-"
docker run --rm --entrypoint which catalog-single:v1 gcc
```
- **Why:** `catalog-single:v1` weighs **328MB** and prints `/usr/bin/gcc` (exit `0`) because `apt-get install gcc libc6-dev` stays in a **195MB** layer inside the final image.

### 2. Failure-first: missing `COPY --from=builder` for `/opt/venv`
```bash
docker build -f Dockerfile.broken -t catalog-broken:v1 .
docker run --rm catalog-broken:v1
```
- **What happens:** Python crashes immediately with `ModuleNotFoundError: No module named 'flask'` and **`ExitCode=1`** because the runtime stage set `ENV PATH="/opt/venv/bin:$PATH"` without copying `/opt/venv` from `builder`.

### 3. Fix with `COPY --from=builder --chown=appuser:appgroup` and non-root `USER appuser`
```dockerfile
FROM python:3.12-slim AS builder
WORKDIR /build
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev \
    && rm -rf /var/lib/apt/lists/*
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app

FROM python:3.12-slim AS runtime
RUN groupadd --gid 10001 appgroup \
    && useradd --uid 10001 --gid 10001 --create-home appuser
WORKDIR /app
ENV PATH="/opt/venv/bin:$PATH"
COPY --from=builder --chown=appuser:appgroup /opt/venv /opt/venv
COPY --from=builder --chown=appuser:appgroup /build/app ./app
USER appuser
EXPOSE 8080
ENTRYPOINT ["python", "-m"]
CMD ["app.server"]
```

### 4. Build the multi-stage runtime image and target the `builder` stage for CI
```bash
docker build -f Dockerfile -t catalog-multi:v1 .
docker build --target builder -f Dockerfile -t catalog-builder:v1 .
```
- **Why:** `--target builder` stops BuildKit at Stage 1 (`335MB`) so CI pipelines can run linters and `pytest` without maintaining a second Dockerfile, while the default build ships only the **135MB** `runtime` stage.

### 5. Compare image sizes, layer history, non-root UID, and absence of `gcc`
```bash
docker images --format "table {{.Repository}}:{{.Tag}}\t{{.Size}}" | grep -E "REPOSITORY|catalog-"
docker image history catalog-single:v1 --format "table {{.Size}}\t{{.CreatedBy}}"
docker image history catalog-multi:v1  --format "table {{.Size}}\t{{.CreatedBy}}"
docker run --rm --entrypoint id catalog-multi:v1
docker run --rm --entrypoint which catalog-multi:v1 gcc
```
- **Verified outputs (Docker 29.10.2):**
  - `catalog-single:v1`: **328MB** (`195MB` gcc layer, `which gcc` -> `/usr/bin/gcc`, exit `0`)
  - `catalog-multi:v1`: **135MB** (**-59%**, `15.9MB` `/opt/venv` copy + `790B` app copy, `id` -> `uid=10001(appuser) gid=10001(appgroup)`, `which gcc` -> exit `1`)

---

## Lesson 12: BuildKit and Buildx — Build Secrets, Cache Mounts and Multi-Platform Images (Stage 3 Finale, 2027)

**Resources:** [Lesson 12 files](stages/stage-03/lesson-12-buildkit-buildx/README.md), including the [challenge](stages/stage-03/lesson-12-buildkit-buildx/challenge/README.md) and [solution](stages/stage-03/lesson-12-buildkit-buildx/solution/README.md). Run commands from that lesson folder. Verified with Docker 29.10.2, Buildx 0.39.1, and BuildKit 0.35.2. The recorded lab uses `--network=host` because its isolated daemon has no bridge network; with a normal Docker installation, that option and its driver option can be omitted.

This lesson continues from the Lesson 11 multi-stage Catalog App, saved here as `Dockerfile.base`. BuildKit executes the build; Buildx is the CLI used to select and control builders.

### 1. Observe ARG and ENV leaking a dummy token
```dockerfile
FROM python:3.12-slim AS builder
WORKDIR /build
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev \
    && rm -rf /var/lib/apt/lists/*
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
COPY requirements.txt .
ARG BUILD_TOKEN
RUN echo "Token: $BUILD_TOKEN" > /build/check.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app

FROM python:3.12-slim AS runtime
RUN groupadd --gid 10001 appgroup \
    && useradd --uid 10001 --gid 10001 --create-home appuser
WORKDIR /app
ARG BUILD_TOKEN
ENV CATALOG_TOKEN=$BUILD_TOKEN
RUN test -n "$CATALOG_TOKEN" && echo "Token present during runtime stage"
ENV PATH="/opt/venv/bin:$PATH"
COPY --from=builder --chown=appuser:appgroup /opt/venv /opt/venv
COPY --from=builder --chown=appuser:appgroup /build/app ./app
USER appuser
EXPOSE 8080
ENTRYPOINT ["python", "-m"]
CMD ["app.server"]
```

```bash
ls -la
nl -ba Dockerfile.leak | sed -n '16,22p'
cat catalog_token.txt .dockerignore
docker buildx build --builder default --network=host --progress=quiet -f Dockerfile.leak --build-arg BUILD_TOKEN="$(cat catalog_token.txt)" -t catalog-leak:v1 .
docker image history --no-trunc catalog-leak:v1 --format '{{.CreatedBy}}' | grep demo-token
docker image inspect catalog-leak:v1 --format '{{json .Config.Env}}' | tr ',' '\n' | grep CATALOG_TOKEN
```

- `ARG BUILD_TOKEN` accepts a build-time value and applies only to its own stage. `ENV CATALOG_TOKEN=$BUILD_TOKEN` stores that value in the image configuration.
- `.dockerignore` keeps `catalog_token.txt` out of the context, but passing its contents with `--build-arg` still exposes the value.
- **Verified output:** image history showed `demo-token-l12-not-real` in the ARG, ENV, and RUN records, and image inspection showed it in `Config.Env`. A multi-stage build does not remove secrets written into the final stage. Rotate any real credential that has leaked.

### 2. Mount a required secret for one RUN step
```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.12-slim AS builder
WORKDIR /build
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev \
    && rm -rf /var/lib/apt/lists/*
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
COPY requirements.txt .
RUN --mount=type=secret,id=catalog_token,required=true \
    test -s /run/secrets/catalog_token \
    && echo "Secret available during build" \
    && pip install --no-cache-dir -r requirements.txt
COPY app ./app

FROM python:3.12-slim AS runtime
RUN groupadd --gid 10001 appgroup \
    && useradd --uid 10001 --gid 10001 --create-home appuser
WORKDIR /app
ENV PATH="/opt/venv/bin:$PATH"
COPY --from=builder --chown=appuser:appgroup /opt/venv /opt/venv
COPY --from=builder --chown=appuser:appgroup /build/app ./app
USER appuser
EXPOSE 8080
ENTRYPOINT ["python", "-m"]
CMD ["app.server"]
```

```bash
nl -ba Dockerfile.secret | sed -n '1,13p'
docker buildx build --builder default --network=host --progress=quiet -f Dockerfile.secret -t catalog-secret:v1 .; echo "Exit code: $?"
docker buildx build --builder default --network=host --progress=plain -f Dockerfile.secret --secret id=catalog_token,src=catalog_token.txt -t catalog-secret:v1 . 2>&1 | grep -E 'Secret available|naming to|ERROR'
docker image history --no-trunc catalog-secret:v1 --format '{{.CreatedBy}}' | grep demo-token || echo 'No demo token in image history'
docker run --rm --network=none --entrypoint python catalog-secret:v1 -c "import os; print('Secret file exists:', os.path.exists('/run/secrets/catalog_token'))"
```

- The first-line syntax directive selects the Dockerfile frontend supporting RUN mounts.
- `id=catalog_token` matches the Dockerfile mount to `--secret id=catalog_token,src=catalog_token.txt`. By default, BuildKit mounts the file at `/run/secrets/catalog_token`.
- `required=true` stops the build if the secret is absent. The recorded failure was `secret catalog_token: not found`, exit code 1.
- `test -s` checks that the file is nonempty; `&&` proceeds to pip only if that check succeeds. The `--no-cache-dir` option here disables pip's download cache.
- **Verified output:** the supplied secret was available during the build, no dummy token appeared in image history, and the secret file did not exist in the running container.
- Do not print secrets or write them into image files. Changing only a secret does not invalidate a cached RUN step. Give running applications their credentials at deployment time.

### 3. Reuse pip downloads with a cache mount
```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.12-slim AS builder
WORKDIR /build
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev \
    && rm -rf /var/lib/apt/lists/*
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
COPY requirements.txt .
RUN --mount=type=secret,id=catalog_token,required=true \
    --mount=type=cache,id=catalog-pip,target=/root/.cache/pip \
    test -s /run/secrets/catalog_token \
    && echo "pip cache contents:" && ls -A /root/.cache/pip \
    && pip install --cache-dir /root/.cache/pip -r requirements.txt
COPY app ./app

FROM python:3.12-slim AS runtime
RUN groupadd --gid 10001 appgroup \
    && useradd --uid 10001 --gid 10001 --create-home appuser
WORKDIR /app
ENV PATH="/opt/venv/bin:$PATH"
COPY --from=builder --chown=appuser:appgroup /opt/venv /opt/venv
COPY --from=builder --chown=appuser:appgroup /build/app ./app
USER appuser
EXPOSE 8080
ENTRYPOINT ["python", "-m"]
CMD ["app.server"]
```

```bash
nl -ba Dockerfile | sed -n '1,14p'
cat requirements.txt
docker buildx build --builder default --network=host --progress=plain --secret id=catalog_token,src=catalog_token.txt -t catalog-cache:v1 . 2>&1 | grep -E 'pip cache|Downloading flask-[0-9].*whl |Using cached flask-[0-9].*whl |Successfully installed|naming to|ERROR'
echo 'itsdangerous==2.2.0' >> requirements.txt
docker buildx build --builder default --network=host --progress=plain --secret id=catalog_token,src=catalog_token.txt -t catalog-cache:v1 . 2>&1 | grep -E 'pip cache|Downloading flask-[0-9].*whl |Using cached flask-[0-9].*whl |Successfully installed|naming to|ERROR'
docker buildx build --builder default --network=host --progress=quiet --target builder --secret id=catalog_token,src=catalog_token.txt -t catalog-cache-builder:v1 . && docker run --rm --network=none --entrypoint python catalog-cache-builder:v1 -c "import os; print('pip cache in image:', os.path.exists('/root/.cache/pip'))"
```

- The second mount attaches the persistent builder cache `catalog-pip` at `/root/.cache/pip`. Pip is directed to the same directory with `--cache-dir`.
- The Docker layer cache skips an unchanged step entirely. A download cache helps when the step must run again because the requirements changed.
- **Verified output:** the first build downloaded Flask. After adding `itsdangerous==2.2.0`, pip reran and reported `Using cached flask-3.1.0-py3-none-any.whl`. The cached pip directory was absent from the builder image.
- Restore the original requirements before continuing: `printf 'flask==3.1.0\n' > requirements.txt`.

### 4. Create a dedicated Buildx builder
```bash
docker buildx version
docker buildx ls
docker buildx build --builder default --platform linux/amd64,linux/arm64 -f Dockerfile.multi . 2>&1 | tail -3
docker buildx create --name catalog-builder --driver docker-container --driver-opt image=moby/buildkit:v0.35.2,network=host --bootstrap
docker buildx ls
nl -ba Dockerfile.multi | sed -n '1,9p'
nl -ba cross_install.py | sed -n '1,25p'
```

- The default docker driver in this lab failed with `Multi-platform build is not supported for the docker driver.`
- `--driver docker-container` starts a separate BuildKit container. The driver options pin its BuildKit image and configure lab networking, while `--bootstrap` starts it immediately.
- `--builder catalog-builder` selects this builder for one command without changing the default builder.
- `FROM --platform=$BUILDPLATFORM` runs the downloader on the build machine. Declare `ARG TARGETOS` and `ARG TARGETARCH` to use the automatic target values inside that stage.
- `cross_install.py` tells pip which binary wheels to download. This matters because MarkupSafe includes compiled code. Downloading without those target options on amd64 previously placed an x86-64 MarkupSafe library in the arm64 image.

### 5. Export and inspect a multi-platform image
```dockerfile
# syntax=docker/dockerfile:1
FROM --platform=$BUILDPLATFORM python:3.12-slim AS downloader
ARG TARGETOS
ARG TARGETARCH
WORKDIR /build
COPY requirements.txt cross_install.py ./
RUN --mount=type=secret,id=catalog_token,required=true \
    test -s /run/secrets/catalog_token \
    && python cross_install.py

FROM python:3.12-slim AS runtime
ARG TARGETOS
ARG TARGETARCH
WORKDIR /app
ENV PYTHONPATH=/opt/packages TARGET_PLATFORM=$TARGETOS/$TARGETARCH
COPY --from=downloader /packages /opt/packages
COPY app ./app
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["python", "-m"]
CMD ["app.server"]
```

```bash
nl -ba Dockerfile.multi | sed -n '12,24p'
docker buildx build --builder catalog-builder --progress=plain --platform linux/amd64,linux/arm64 -f Dockerfile.multi --secret id=catalog_token,src=catalog_token.txt --output type=oci,dest=/tmp/catalog-multiplatform.tar -t catalog-multiplatform:v1 . 2>&1 | grep -E 'Target:|Build machine:|Downloading markupsafe.*whl$|manifest list|ERROR'
nl -ba inspect_oci.py | sed -n '1,18p'
python3 inspect_oci.py /tmp/catalog-multiplatform.tar
docker buildx build --builder catalog-builder --progress=quiet --platform linux/amd64 -f Dockerfile.multi --secret id=catalog_token,src=catalog_token.txt --load -t catalog-amd64:v1 .
docker run --rm --network=none --entrypoint python catalog-amd64:v1 -c "import os, app.server; print(os.environ['TARGET_PLATFORM']); print(app.server.app.test_client().get('/health').get_json())"
```

- The runtime `FROM` omits a platform, so each variant receives the Python base image for its target. It contains no RUN instruction, avoiding the need to execute ARM code on this amd64 host.
- `--output type=oci,dest=...` writes both platforms into a local OCI archive. `inspect_oci.py` follows the OCI index to each manifest, configuration, and layer, then reads the architecture field of ELF binary headers.
- **Verified output:** amd64 contained x86-64 Python and MarkupSafe; arm64 contained AArch64 versions. Additional attestation manifests describe provenance. The loaded amd64 image returned health status `ok` as UID 10001. The arm64 image was inspected but not executed because this lab had no ARM emulator.
- In production, use `--push` to publish multiple platforms to a registry, test each architecture, and prune old builder caches periodically.

Restore the requirements file after the cache demonstration with `printf 'flask==3.1.0\n' > requirements.txt`, and remove the lesson builder when finished with `docker buildx rm catalog-builder`.

---

## Lesson 13: Docker Networks and Container DNS: Bridge, Host, None and User-Defined Networks

**Stage 4 Opener — Verified on Docker Engine 29.10.2**  
Lab files: [`stages/stage-04/lesson-13-docker-networks-dns/`](stages/stage-04/lesson-13-docker-networks-dns/)

### 1. Build the Minimal Lab Responders

```bash
cd stages/stage-04/lesson-13-docker-networks-dns
docker build -f Dockerfile.api -t catalog-api:v1 .
docker build -f Dockerfile.db -t catalog-db:v1 .
```

- `catalog-api:v1` listens on `0.0.0.0:8080` and returns JSON on `/health`.
- `catalog-db:v1` listens on `0.0.0.0:5432` and returns JSON on `/status`.

### 2. Default Bridge: Missing Container DNS vs Raw IP Connectivity

```bash
docker network ls
docker run -d --name catalog-api catalog-api:v1
docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' catalog-api
docker run --rm alpine:3.21 grep -E '^(nameserver|options)' /etc/resolv.conf
docker run --rm alpine:3.21 wget -T 2 -qO- http://catalog-api:8080/health
docker run --rm alpine:3.21 wget -T 2 -qO- http://172.17.0.2:8080/health
docker rm -f catalog-api
```

- Containers started without `--network` attach to the default `bridge` (`docker0`) and inherit the host's `/etc/resolv.conf`.
- Calling `http://catalog-api:8080/health` fails because the host resolver does not know container names, while calling `http://172.17.0.2:8080/health` succeeds immediately.
- Never hardcode container IPs; they change when containers restart or recreate.

### 3. User-Defined Bridge and Embedded DNS (`127.0.0.11`)

```bash
docker network create --driver bridge --subnet 172.28.0.0/24 catalog-net
docker network inspect catalog-net --format '{{.Name}} | {{.Driver}} | {{(index .IPAM.Config 0).Subnet}} | gw={{(index .IPAM.Config 0).Gateway}}'
docker run -d --name catalog-api --network catalog-net --network-alias api catalog-api:v1
docker run --rm --network catalog-net alpine:3.21 grep -E '^(nameserver|options)' /etc/resolv.conf
docker run --rm --network catalog-net alpine:3.21 sh -c 'getent hosts catalog-api && getent hosts api'
docker run --rm --network catalog-net alpine:3.21 wget -T 2 -qO- http://catalog-api:8080/health
docker run --rm --network catalog-net alpine:3.21 wget -T 2 -qO- http://api:8080/health
docker rm -f catalog-api && docker network rm catalog-net
```

- Every user-defined bridge configures `nameserver 127.0.0.11` and `options ndots:0` inside attached containers.
- Docker's embedded DNS server resolves both container names (`catalog-api`) and `--network-alias` names (`api`) to the container's current IP (`172.28.0.2`).

### 4. Multi-Tier Isolation, `--internal`, and Dynamic `docker network connect`

```bash
docker network create --driver bridge --subnet 172.28.1.0/24 app-net
docker network create --driver bridge --internal --subnet 172.29.0.0/24 db-net
docker network inspect db-net --format '{{.Name}} | internal={{.Internal}} | subnet={{(index .IPAM.Config 0).Subnet}}'
docker run -d --name app-api --network app-net catalog-api:v1
docker run -d --name catalog-db --network db-net catalog-db:v1
docker run --rm --network app-net alpine:3.21 wget -T 2 -qO- http://catalog-db:5432/status
docker network connect db-net app-api
docker inspect -f '{{range $k,$v := .NetworkSettings.Networks}}{{$k}}={{$v.IPAddress}} {{end}}' app-api
docker exec app-api wget -T 2 -qO- http://catalog-db:5432/status
docker network disconnect db-net app-api
docker rm -f app-api catalog-db && docker network rm app-net db-net
```

- `--internal` removes the external gateway route so database containers cannot initiate outbound internet connections.
- Clients on `app-net` cannot resolve or reach `catalog-db` on `db-net`.
- `docker network connect db-net app-api` attaches a second interface to the running API container without restarting it, bridging the two tiers cleanly.

### 5. Comparing `--network none` and `--network host`

```bash
docker run --rm --network none alpine:3.21 ip addr
docker run --rm --network none alpine:3.21 wget -T 2 -qO- http://1.1.1.1
docker run --rm --network host alpine:3.21 ip addr | head -n 10
docker run -d --rm --name host-api --network host catalog-api:v1
curl -s http://127.0.0.1:8080/health
docker rm -f host-api
```

- `--network none` provides only loopback (`127.0.0.1`) with zero external interfaces (`Network unreachable`) — ideal for offline batch or untrusted workloads.
- `--network host` shares the Linux host network stack directly with zero NAT and no `-p` port publishing required.

### 6. Troubleshooting Loopback Bind (`127.0.0.1` vs `0.0.0.0`) and Pruning Unused Networks

```bash
docker network create --driver bridge --subnet 172.31.0.0/24 debug-net
docker run -d --name loopback-api --network debug-net -v "$PWD/loopback.conf:/etc/nginx/conf.d/default.conf:ro" catalog-api:v1
docker run -d --name healthy-api --network debug-net catalog-api:v1
docker run --rm --network debug-net alpine:3.21 getent hosts loopback-api
docker run --rm --network debug-net alpine:3.21 wget -T 2 -qO- http://loopback-api:8080/health
docker run --rm --network debug-net alpine:3.21 wget -T 2 -qO- http://healthy-api:8080/health
docker rm -f loopback-api healthy-api
docker network prune -f
docker network ls
```

- When `getent hosts` resolves an IP yet `wget` returns `Connection refused`, check the target process bind address: listening on `127.0.0.1` accepts only same-container traffic; listening on `0.0.0.0` accepts peer container traffic.
- `docker network prune -f` removes all unused user-defined networks while preserving the three built-in defaults (`bridge`, `host`, `none`).

---

## Lesson 14: Bind Mounts, Named Volumes and tmpfs: Where Container Data Really Lives

**Stage 4 — Verified on Docker Engine 29.10.2**  
Lab files: [`stages/stage-04/lesson-14-bind-mounts-volumes-tmpfs/`](stages/stage-04/lesson-14-bind-mounts-volumes-tmpfs/)

### 1. Ephemeral Writable Layer (`docker diff` and Data Loss on `docker rm`)

```bash
docker volume ls
docker run --name ephemeral-app alpine:3.21 sh -c 'mkdir -p /var/lib/catalog && echo "order-1001,created" > /var/lib/catalog/orders.txt && cat /var/lib/catalog/orders.txt'
docker diff ephemeral-app
docker rm -f ephemeral-app
docker run --rm alpine:3.21 cat /var/lib/catalog/orders.txt
```

- `docker diff` lists filesystem changes in the container's writable layer (`A` = added, `C` = changed).
- Removing the container with `docker rm -f` destroys its writable layer permanently; a fresh container from the same image has no `/var/lib/catalog/orders.txt`.

### 2. Bind Mounts: Two-Way Host Sync and Read-Only Protection

```bash
docker run --rm --mount type=bind,source="$PWD/app-config",target=/etc/catalog alpine:3.21 sh -c 'cat /etc/catalog/settings.env && echo "written-from-container" > /etc/catalog/container-note.txt'
cat app-config/container-note.txt
docker run --rm --mount type=bind,source="$PWD/app-config",target=/etc/catalog,readonly alpine:3.21 sh -c 'head -n 2 /etc/catalog/settings.env && touch /etc/catalog/blocked.txt'
rm -f app-config/container-note.txt
```

- Bind mounts map a specific host directory directly into the container for immediate two-way synchronization.
- Adding `readonly` blocks container writes with `Read-only file system` while keeping config files readable.

### 3. Named Volumes: Persistent Storage Managed by Docker

```bash
docker volume create catalog-data
docker volume inspect catalog-data --format '{{.Name}} | driver={{.Driver}} | mountpoint={{.Mountpoint}}'
docker run --name writer-1 --mount type=volume,source=catalog-data,target=/data alpine:3.21 sh -c 'echo "catalog-record-2027" > /data/records.log && cat /data/records.log'
docker rm -f writer-1
docker run --name reader-2 --mount type=volume,source=catalog-data,target=/data alpine:3.21 cat /data/records.log
docker inspect --format '{{range .Mounts}}type={{.Type}} name={{.Name}} dst={{.Destination}} rw={{.RW}}{{end}}' reader-2
docker rm -f reader-2
```

- Named volumes live under Docker's data root (`Mountpoint`) with an independent lifecycle: data written by `writer-1` survives `docker rm -f writer-1` and is read untouched by `reader-2`.

### 4. `tmpfs` In-Memory Mounts: RAM-Only Storage with Size Caps

```bash
docker run -d --name tmpfs-app --mount type=tmpfs,destination=/run/scratch,tmpfs-size=16m alpine:3.21 sleep 300
docker exec tmpfs-app df -h /run/scratch
docker exec tmpfs-app sh -c 'echo "ephemeral-session-key" > /run/scratch/session.key && cat /run/scratch/session.key'
docker diff tmpfs-app
docker restart tmpfs-app
docker exec tmpfs-app ls -la /run/scratch
docker rm -f tmpfs-app
```

- `tmpfs-size=16m` caps the RAM filesystem at 16 MiB.
- Files written inside `/run/scratch` never enter the container's writable layer on disk and vanish completely on `docker restart` or `docker stop`.

### 5. Explicit `--mount` Fail-Fast Behavior and Volume Cleanup

```bash
docker run --rm --mount type=bind,source=/tmp/l14-lab/missing-dir,target=/data alpine:3.21 ls /data
docker volume ls
docker volume rm catalog-data
docker volume ls
```

- Unlike `-v`, `--mount type=bind` fails loudly if the host source path does not exist, catching path typos before they silently create empty directories.

---

## Lesson 15: Volumes in Practice: Permissions, Backups, Restore and docker volume Commands

**Stage 4 — Verified on Docker Engine 29.10.2**  
Lab files: [`stages/stage-04/lesson-15-volumes-permissions-backups-restore/`](stages/stage-04/lesson-15-volumes-permissions-backups-restore/)

### 1. Fixing Non-Root Container Volume Permissions (`UID 1000:1000`)

```bash
docker volume create catalog-db-vol
docker run --rm --user 1000:1000 --mount type=volume,source=catalog-db-vol,target=/var/lib/catalog alpine:3.21 sh -c 'echo "schema-v1" > /var/lib/catalog/seed.txt'
docker run --rm --mount type=volume,source=catalog-db-vol,target=/var/lib/catalog alpine:3.21 ls -ld /var/lib/catalog
docker run --rm --mount type=volume,source=catalog-db-vol,target=/var/lib/catalog alpine:3.21 chown -R 1000:1000 /var/lib/catalog
docker run --rm --user 1000:1000 --mount type=volume,source=catalog-db-vol,target=/var/lib/catalog alpine:3.21 sh -c 'echo "schema-v1,products=42" > /var/lib/catalog/seed.txt && id && cat /var/lib/catalog/seed.txt'
```

- Empty named volumes default to `root:root` (`0755`), so non-root containers fail with `Permission denied` until ownership matches their numeric UID:GID.

### 2. Backing Up a Named Volume via Ephemeral Read-Only Helper

```bash
docker run --rm --user 1000:1000 --mount type=volume,source=catalog-db-vol,target=/var/lib/catalog alpine:3.21 sh -c 'printf "id,item,qty\n1,keyboard,12\n2,monitor,5\n" > /var/lib/catalog/orders.csv && ls -la /var/lib/catalog'
docker run --rm --mount type=volume,source=catalog-db-vol,target=/source,readonly --mount type=bind,source="$PWD/backups",target=/backup alpine:3.21 tar -czf /backup/catalog-db-backup.tar.gz -C /source .
ls -lh backups/catalog-db-backup.tar.gz
tar -tzvf backups/catalog-db-backup.tar.gz
```

- Mounting `catalog-db-vol` with `readonly` guarantees the backup container cannot mutate live volume data, while `tar` preserves numeric `1000:1000` ownership.

### 3. Restoring a Backup Into a Fresh Named Volume

```bash
docker volume create catalog-db-restored
docker run --rm --mount type=volume,source=catalog-db-restored,target=/target --mount type=bind,source="$PWD/backups",target=/backup,readonly alpine:3.21 tar -xzf /backup/catalog-db-backup.tar.gz -C /target
docker run --rm --user 1000:1000 --mount type=volume,source=catalog-db-restored,target=/var/lib/catalog alpine:3.21 sh -c 'ls -la /var/lib/catalog && cat /var/lib/catalog/seed.txt && cat /var/lib/catalog/orders.csv'
```

### 4. Labeling, Filtering, Disk Auditing & Safe Filtered Pruning

```bash
docker volume create --label env=prod --label keep=true catalog-prod-vol
docker volume create scratch-temp-vol
docker volume ls
docker volume ls --filter label=env=prod
docker system df -v | sed -n '/Local Volumes space usage:/,$p'
docker create --name hold-ref --mount type=volume,source=catalog-db-restored,target=/data alpine:3.21 true
docker volume rm catalog-db-restored
docker rm hold-ref
docker volume prune -a -f --filter label!=keep=true
docker volume ls
docker volume rm catalog-prod-vol
docker volume ls
```

- `docker volume rm` refuses to remove any volume referenced by a running or stopped container.
- `docker volume prune -a -f --filter label!=keep=true` reclaims unused volumes while preserving labeled production volumes.

---

## Lesson 16: Milestone 1 — Containerize the Catalog App with a DB Volume and Private Network

**Stage 4 Finale — Verified on Docker Engine 29.10.2**  
Lab files: [`stages/stage-04/lesson-16-milestone-1-catalog-app-db-network/`](stages/stage-04/lesson-16-milestone-1-catalog-app-db-network/)

### 1. Build Multi-Stage Non-Root API, Create Internal Network & Labeled Volume

```bash
docker build -t catalog-api:1.0 .
docker images catalog-api:1.0 --format 'table {{.Repository}}:{{.Tag}}\t{{.ID}}\t{{.Size}}'
docker network create --subnet 172.30.10.0/24 catalog-edge-net
docker network create --internal --subnet 172.30.20.0/24 catalog-db-net
docker volume create --label env=prod --label keep=true catalog-pg-data
docker network ls --filter name=catalog
```

### 2. Launch PostgreSQL 16 (Internal Only) & Hardened Catalog API

```bash
docker run -d --name catalog-db \
  --network catalog-db-net \
  -e POSTGRES_DB=catalog \
  -e POSTGRES_USER=catalog_user \
  -e POSTGRES_PASSWORD=catalog_pass_2027 \
  --mount type=volume,source=catalog-pg-data,target=/var/lib/postgresql/data \
  --mount type=bind,source="$PWD/init.sql",target=/docker-entrypoint-initdb.d/init.sql,readonly \
  postgres:16-alpine
docker exec catalog-db pg_isready -U catalog_user -d catalog
docker run -d --name catalog-api --network catalog-edge-net -e DB_HOST=catalog-db catalog-api:1.0
docker network connect catalog-db-net catalog-api
docker exec catalog-api id
docker run --rm --network catalog-edge-net alpine:3.21 wget -qO- http://catalog-api:8080/health
docker run --rm --network catalog-edge-net alpine:3.21 wget -qO- http://catalog-api:8080/items
```

### 3. Write Data, Destroy PostgreSQL, Prove Persistence

```bash
docker run --rm --network catalog-edge-net alpine:3.21 wget -qO- --post-data='{"name":"Kubernetes 2027 Lab","category":"orchestration"}' --header='Content-Type: application/json' http://catalog-api:8080/items
docker rm -f catalog-db
docker run -d --name catalog-db --network catalog-db-net -e POSTGRES_DB=catalog -e POSTGRES_USER=catalog_user -e POSTGRES_PASSWORD=catalog_pass_2027 --mount type=volume,source=catalog-pg-data,target=/var/lib/postgresql/data postgres:16-alpine
docker run --rm --network catalog-edge-net alpine:3.21 wget -qO- http://catalog-api:8080/items
```

### 4. Backup & Restore Verification on the PostgreSQL Volume

```bash
docker stop catalog-db
docker run --rm --mount type=volume,source=catalog-pg-data,target=/source,readonly --mount type=bind,source="$PWD/backups",target=/backup alpine:3.21 tar -czf /backup/catalog-pg-backup.tar.gz -C /source .
docker start catalog-db
docker volume create catalog-pg-restored
docker run --rm --mount type=volume,source=catalog-pg-restored,target=/target --mount type=bind,source="$PWD/backups",target=/backup,readonly alpine:3.21 tar -xzf /backup/catalog-pg-backup.tar.gz -C /target
docker run --rm --mount type=volume,source=catalog-pg-restored,target=/data alpine:3.21 sh -c 'ls -ld /data /data/PG_VERSION && cat /data/PG_VERSION'
```

### 5. Live Troubleshooting Pass (Fixing a Missing Private Network)

```bash
docker run -d --name catalog-api-debug --network catalog-edge-net -e DB_HOST=catalog-db catalog-api:1.0
docker run --rm --network catalog-edge-net alpine:3.21 wget -S -qO- http://catalog-api-debug:8080/health
docker logs --tail 3 catalog-api-debug
docker inspect --format '{{range $k,$v := .NetworkSettings.Networks}}{{$k}} {{end}}' catalog-api-debug
docker network connect catalog-db-net catalog-api-debug
docker run --rm --network catalog-edge-net alpine:3.21 wget -qO- http://catalog-api-debug:8080/health
```

### Stage 4 Challenge (Before Starting Stage 5: Docker Compose)

Put every skill from Stage 4 together without looking at the commands above:
1. Create a fresh `--internal` bridge network named `challenge-db-net` and a labeled named volume `challenge-pg-data` (`keep=true`).
2. Start PostgreSQL 16 attached only to `challenge-db-net` and prove with `docker run --rm --network challenge-db-net alpine:3.21 wget -T 2 -qO- https://example.com` that external egress is blocked.
3. Run `catalog-api:1.0` connected to both `catalog-edge-net` and `challenge-db-net`, insert two new catalog items via `POST /items`, destroy and recreate PostgreSQL, and verify both items survive.
4. Take a read-only `tar.gz` backup of `challenge-pg-data`, restore it into `challenge-pg-restored`, boot a second PostgreSQL container against `challenge-pg-restored`, and query `SELECT count(*) FROM items;` via `psql`.
5. Run `docker volume prune -a -f --filter label!=keep=true` and verify `challenge-pg-data` survives while unlabeled scratch volumes are reclaimed.

**Up Next — Stage 5 (Lesson 17):** Replace all of these manual `docker network`, `docker volume`, and `docker run` commands with one declarative `compose.yaml` file using Docker Compose from scratch.

---

## Lesson 17: Docker Compose from Scratch: Services, Networks and Volumes in compose.yaml

**Stage 5 Opener — Verified on Docker Engine 29.10.2 & Docker Compose v5.8.1**  
Lab files: [`stages/stage-05/lesson-17-docker-compose-from-scratch/`](stages/stage-05/lesson-17-docker-compose-from-scratch/)

### 1. Check Tooling & Validate `compose.yaml`

```bash
docker compose version
docker compose config --services
docker compose config --networks
docker compose config --volumes
```

- Modern Compose files use `compose.yaml` without the obsolete top-level `version:` key.

### 2. Single-Command Stack Launch (`docker compose up -d --build`)

```bash
docker compose up -d --build
docker compose ps
docker network ls --filter label=com.docker.compose.project=catalog-stack
docker volume ls --filter label=com.docker.compose.project=catalog-stack
```

- Compose automatically namespaces every created network and volume with the project name (`catalog-stack`).

### 3. Automatic Service DNS, Live API Writes & Service Logs

```bash
docker compose exec -T api getent hosts db
docker run --rm --network catalog-stack_edge-net alpine:3.21 wget -qO- http://api:8080/health
docker run --rm --network catalog-stack_edge-net alpine:3.21 wget -qO- http://api:8080/items
docker run --rm --network catalog-stack_edge-net alpine:3.21 wget -qO- --post-data='{"name":"Compose Stack 2027","category":"compose"}' --header='Content-Type: application/json' http://api:8080/items
docker compose logs --tail 6 api
```

### 4. Lifecycle Safety: `compose down` (Preserves Volumes) vs `compose down -v`

```bash
docker compose down
docker volume ls --filter label=com.docker.compose.project=catalog-stack
docker compose up -d
docker run --rm --network catalog-stack_edge-net alpine:3.21 wget -qO- http://api:8080/items
docker compose down -v
docker compose ps -a
docker network ls --filter label=com.docker.compose.project=catalog-stack
docker volume ls --filter label=com.docker.compose.project=catalog-stack
```

- Plain `docker compose down` removes containers and networks while preserving `catalog-stack_pg-data`. Add `-v` only when you intentionally want to wipe declared named volumes.

---

## Lesson 18: Compose Healthchecks, Dependencies, .env Files, Profiles and Overrides

| Command | What It Does |
|---|---|
| `docker compose -f compose.yaml config` | Validates `compose.yaml` and shows resolved `.env` variable substitutions |
| `docker compose -f compose.yaml up -d --build --wait` | Builds and starts the stack, waiting until `db` and `api` both pass healthchecks |
| `docker compose -f compose.yaml --profile ops up -d` | Starts the optional `db-client` container defined under `profiles: ["ops"]` |
| `docker compose config` | Automatically merges `compose.yaml` + `compose.override.yaml` for local dev |
| `docker compose -f compose.yaml -f compose.prod.yaml up -d --wait` | Bypasses `compose.override.yaml` and applies explicit production overrides |
| `docker compose -f compose.yaml --profile ops down -v` | Tears down all core and profiled containers, networks, and named volumes |

---

## Lesson 19: Compose for Development: Watch Mode, Bind-Mounted Code and Compose Secrets

| Command | What It Does |
|---|---|
| `chmod 600 secrets/db_password.txt` | Locks local secret file permissions before mounting via Compose Secrets |
| `docker compose up -d --build --wait` | Builds and starts the stack with `/run/secrets/db_password` and waits until healthy |
| `docker compose exec -T api ls -la /run/secrets/db_password` | Verifies the secret file is mounted inside `api` with zero plaintext env vars |
| `docker compose -f compose.yaml -f compose.dev.yaml up -d --wait` | Layers read-only bind-mounted `app.py` for local development |
| `docker compose watch --no-up` | Watches `./app.py` and automatically runs `sync+restart` on save without bind mounts |
| `docker compose down -v && docker compose ps -a` | Cleanly removes containers, networks, and volumes |

---

## Lesson 20: Milestone 2 — Run the Catalog + PostgreSQL Stack with Secrets and Healthchecks

| Command | What It Does |
|---|---|
| `docker compose -f compose.yaml -f compose.prod.yaml config` | Validates merged production config with secrets, healthchecks, restart policies, and memory limits |
| `docker compose -f compose.yaml -f compose.prod.yaml up -d --build --wait` | Builds and starts the hardened stack, waiting until both `db` and `api` report `healthy` |
| `docker compose -f compose.yaml -f compose.prod.yaml logs --tail 5 api` | Diagnoses PostgreSQL authentication errors when `api` flips to `unhealthy` (HTTP `503`) |
| `docker compose -f compose.yaml -f compose.prod.yaml restart api` | Reloads the restored `/run/secrets/db_password` file and returns `api` to `healthy` |
| `docker compose -f compose.yaml -f compose.prod.yaml --profile ops up -d` | Launches the profiled `db-client` container for private SQL verification over `db-net` |
| `docker compose -f compose.yaml -f compose.prod.yaml --profile ops down` | Tears down containers and networks while preserving `catalog-stack_pg-data` |

---

## Lesson 21: Container Security — Non-Root Users, Capabilities, Read-Only Root and Isolation

| Command | What It Does |
|---|---|
| `docker build --progress=quiet -t catalog-api:root -f Dockerfile.insecure . && docker run --rm catalog-api:root id` | Builds the original image from Dockerfile.insecure and overrides its command with id, showing that the default process is root (UID 0). |
| `cat Dockerfile.insecure Dockerfile` | Displays both Dockerfiles. The hardened Dockerfile installs dependencies as root, creates appgroup and appuser with ID 10001, copies app.py with matching ownership, and switches to USER 10001:10001. |
| `docker build --progress=quiet -t catalog-api:hardened -f Dockerfile . && docker run --rm catalog-api:hardened id` | Builds the hardened image and shows that its default process runs as the non-root application user. |
| `docker run --rm --user 10001:10001 catalog-api:root id` | Overrides the original image's user for a single container without rebuilding the image. |
| `docker run --rm alpine:3.21 grep -E '^(Uid\|NoNewPrivs\|CapEff):' /proc/1/status` | Reads the main process identity, privilege restriction, and effective capability bitmask from the kernel. |
| `docker run --rm --user 10001:10001 --cap-drop=ALL --security-opt=no-new-privileges:true alpine:3.21 grep -E '^(Uid\|NoNewPrivs\|CapEff):' /proc/1/status` | Runs as a non-root user, removes every capability, and prevents the process and its children from gaining privileges through setuid programs or file capabilities. |
| `docker run --rm --cap-drop=ALL --cap-add=NET_BIND_SERVICE --security-opt=no-new-privileges:true alpine:3.21 grep -E '^(NoNewPrivs\|CapEff):' /proc/1/status` | Removes all capabilities and restores only NET_BIND_SERVICE, represented by bit 10 of the effective capability mask. |
| `docker run -d --name ro-broken --read-only --user 10001:10001 --cap-drop=ALL --security-opt=no-new-privileges:true catalog-api:hardened && sleep 1` | Starts a detached read-only container without a writable temporary mount. |
| `docker exec ro-broken wget -S -O - http://127.0.0.1:8080/cache-test 2>&1 \| grep -E 'HTTP/\|Read-only file system'` | Requests the cache endpoint and captures the HTTP 500 response caused by the blocked write. |
| `docker logs --tail 3 ro-broken` | Shows Errno 30 and the exact path that the application could not write. |
| `docker rm -f ro-broken && docker run -d --name ro-fixed --read-only --tmpfs /tmp:rw,noexec,nosuid,size=32m --user 10001:10001 --cap-drop=ALL --security-opt=no-new-privileges:true catalog-api:hardened && sleep 1` | Removes the failed container and recreates it with a 32 MB tmpfs at /tmp. The mount is writable, disallows direct execution, and ignores setuid and setgid bits. |
| `docker exec ro-fixed wget -qO- http://127.0.0.1:8080/cache-test` | Confirms that temporary cache writes now succeed as UID 10001. |
| `docker exec ro-fixed sh -c 'touch /app/evil.sh; echo "touch exit code: $?"' && docker rm -f ro-fixed` | Confirms that writing to /app still fails, prints the nonzero exit code, and removes the test container. |
| `docker run --rm --pids-limit 100 --memory 256m alpine:3.21 sh -c 'echo pids.max=$(cat /sys/fs/cgroup/pids.max); echo memory.max=$(cat /sys/fs/cgroup/memory.max)'` | Applies process and memory limits directly with docker run and reads the resulting Linux cgroup v2 values. |
| `docker compose config --quiet && sed -n '/^  api:/,/^    environment:/p' compose.yaml` | Validates the Compose configuration quietly and displays the API service's security settings. |
| `docker compose up -d --build --wait 2>&1` | Builds and starts the hardened stack in the background, waiting for both healthchecks. |
| `docker compose ps --format 'table {{.Name}}\t{{.Status}}\t{{.Service}}'` | Lists the service containers and confirms that the database and API are healthy. |
| `docker inspect --format 'User={{.Config.User}} ReadonlyRootfs={{.HostConfig.ReadonlyRootfs}} CapDrop={{.HostConfig.CapDrop}} SecurityOpt={{.HostConfig.SecurityOpt}} PidsLimit={{.HostConfig.PidsLimit}} Memory={{.HostConfig.Memory}}' catalog-stack-api-1` | Extracts the user and runtime security and resource settings stored by the Docker daemon. |
| `docker compose exec -T api sh -c 'id && grep -E "^(NoNewPrivs\|CapEff):" /proc/1/status'` | Runs a noninteractive command inside the API service to verify its user, capabilities, and privilege restriction. |
| `docker run --rm --network catalog-stack_edge-net alpine:3.21 sh -c 'for p in health cache-test items; do wget -qO- http://api:8080/$p; done'` | Uses a temporary container on edge-net to verify health, temporary writes, and a query against PostgreSQL. |
| `docker compose down -v && docker compose ps -a` | Removes the lab containers, networks, and named volume, then lists all remaining Compose containers. Omit -v to preserve database data. |

---

## Lesson 22: Registries — Tag, Push and Pull Images with Docker Hub and GHCR

| Command | What It Does |
|---|---|
| `docker run -d --name local-reg -p 5050:5000 registry:2` | Starts a local OCI/Docker v2 registry on `localhost:5050` with zero external credentials |
| `docker tag catalog-api:hardened localhost:5050/catalog/api:v2.1.0` | Creates a lightweight tag pointer sharing the same Image ID for the local registry |
| `docker tag catalog-api:hardened ghcr.io/emmanuelcorels/catalog-api:v2.1.0` | Tags an image using the GitHub Container Registry `ghcr.io/OWNER/IMAGE:TAG` convention |
| `docker push localhost:5050/catalog/api:v2.1.0` | Pushes layers and manifest to the local registry and returns its SHA-256 digest |
| `curl -s http://localhost:5050/v2/catalog/api/tags/list` | Queries the live Registry v2 HTTP API to list stored tags |
| `docker pull "localhost:5050/catalog/api@sha256:..."` | Pulls an image pinned by its immutable cryptographic manifest digest |
| `echo "$GHCR_TOKEN" \| docker login ghcr.io -u OWNER --password-stdin` | Authenticates safely to GHCR without exposing tokens in shell history |
| `docker buildx build --platform linux/amd64,linux/arm64 -f Dockerfile.multiarch -t localhost:5050/catalog/api:multiarch --push .` | Builds and pushes a unified multi-architecture OCI Image Index |
| `docker buildx imagetools inspect localhost:5050/catalog/api:multiarch` | Inspects the multi-platform OCI Image Index and per-architecture manifest digests |

---

## Lesson 23: Image Scanning and SBOMs with Docker Scout and Trivy: Fixing Findings (`stage-06/lesson-23/`)

| Command | What it does |
| --- | --- |
| `grep " trivy_0.77.0_Linux-64bit.tar.gz$" trivy_0.77.0_checksums.txt \| sha256sum -c -` | Verifies the SHA-256 checksum of the pinned Trivy v0.77.0 release archive before installing. |
| `docker build -f Dockerfile.vulnerable -t catalog-api:v1-vuln .` | Builds the deliberately outdated Python 3.9.16 Bullseye image (906 MB) to observe real CVEs. |
| `trivy image --scanners vuln --severity HIGH,CRITICAL --format table catalog-api:v1-vuln` | Scans the vulnerable image and lists HIGH/CRITICAL CVEs (260 CRITICAL, 3,990 HIGH). |
| `trivy image --scanners vuln --exit-code 1 --severity HIGH,CRITICAL --ignore-unfixed catalog-api:v1-vuln` | Enforces a CI security gate that exits 1 when fixable HIGH or CRITICAL CVEs are present. |
| `docker build -f Dockerfile.hardened -t catalog-api:v2-fixed .` | Builds the multi-stage Python 3.12 Alpine image with `apk upgrade --no-cache` and non-root `USER 10001:10001` (54.5 MB, 0 HIGH/CRITICAL CVEs). |
| `trivy image --format cyclonedx --output sbom-cyclonedx.json catalog-api:v2-fixed` | Generates a CycloneDX 1.7 SBOM (40 components) for automated vulnerability tracking. |
| `trivy image --format spdx-json --output sbom-spdx.json catalog-api:v2-fixed` | Generates an SPDX 2.3 SBOM (41 packages) for compliance and licensing audits. |
| `docker buildx build --builder sbom-builder --sbom=true --provenance=mode=max -f Dockerfile.hardened -t localhost:5050/catalog-api:v2-attested --push .` | Pushes the hardened image with embedded Syft SBOM and SLSA provenance attestations inside the OCI Image Index. |
| `docker buildx imagetools inspect localhost:5050/catalog-api:v2-attested --format '{{json .Provenance}}'` | Inspects the SLSA provenance attestation linked to the pushed image digest. |

---

## Lesson 24: Sign and Verify Container Images with Cosign and Sigstore (`stage-06/lesson-24/`)

| Command | What it does |
| --- | --- |
| `grep " cosign-linux-amd64$" cosign_checksums.txt \| sha256sum -c -` | Verifies the SHA-256 checksum of the pinned Cosign v3.1.7 binary before installing. |
| `cosign generate-key-pair` | Generates an encrypted ECDSA signing key pair (`cosign.key` kept secret in CI vault, `cosign.pub` distributed for verification). |
| `DIGEST=$(docker inspect --format '{{index .RepoDigests 0}}' localhost:5050/catalog-api:v2-fixed)` | Resolves the immutable SHA-256 digest so signing targets exact manifest bytes instead of a mutable tag. |
| `cosign sign --key cosign.key --use-signing-config=false --new-bundle-format=false --tlog-upload=false -y "$DIGEST"` | Signs the approved image by immutable digest and pushes the `.sig` artifact to the local registry. |
| `cosign verify --key cosign.pub --new-bundle-format=false --rekor-threshold=0 --private-infrastructure "$DIGEST"` | Verifies the cryptographic signature (exits `0` for approved digest, `10` for tampered/unsigned digest). |
| `cosign attest --key cosign.key --predicate sbom-cyclonedx.json --type cyclonedx --use-signing-config=false --new-bundle-format=false --tlog-upload=false -y "$DIGEST"` | Wraps and signs Lesson 23's CycloneDX SBOM as an in-toto attestation bound to the image digest. |
| `cosign verify-attestation --key cosign.pub --type cyclonedx --new-bundle-format=false --rekor-threshold=0 --private-infrastructure "$DIGEST"` | Verifies that the CycloneDX SBOM attestation is authentic and bound to the exact digest. |

---

## Lesson 25: Docker Troubleshooting — Build Failures, Exited Containers, Ports and Volumes (`stage-06/lesson-25/`)

| Command | What it does |
| --- | --- |
| `docker build --progress=plain -f Dockerfile.bad-copy -t catalog-api:broken .` | Reveals full BuildKit step stderr to diagnose missing `COPY` context paths. |
| `docker build --progress=plain --no-cache -f Dockerfile.fixed -t catalog-api:v25 .` | Rebuilds cleanly from scratch without stale cache layers. |
| `docker ps -a && docker logs <name> && docker inspect --format 'ExitCode={{.State.ExitCode}} OOMKilled={{.State.OOMKilled}}' <name>` | Diagnoses exit codes `1`, `125`, `126`, `127`, and `137` (OOMKilled). |
| `docker events --since 2m --until 0s --filter container=oom-demo` | Shows the exact `oom` and `die` container event timeline. |
| `docker port <name> && ss -tlnp \| grep 18080` | Troubleshoots `127.0.0.1` container loopback traps and `port is already allocated` (`exit 125`) conflicts. |
| `sudo chown 10001:10001 /tmp/l25-root-data` | Fixes non-root `USER 10001:10001` `Permission denied` errors on bind-mounted directories. |
| `docker volume create catalog-data && docker volume ls` | Contrasts clean named volumes against random 64-hex anonymous volumes. |
| `docker exec port-ok sh -c 'id && ps aux && ls -la /app' && docker system df && docker container prune -f` | Inspects a live running container and reclaims stopped-container disk space safely. |

---

## Lesson 26: Milestone 3 — Ship a Hardened, Scanned, Signed and Digest-Pinned Catalog Image (`stage-06/lesson-26/`)

| Command | What it does |
| --- | --- |
| `docker compose -f compose.registry.yaml up -d` | Starts the local OCI registry (`local-reg-l26`) on `127.0.0.1:5060`. |
| `trivy image --severity HIGH,CRITICAL --exit-code 1 localhost:5060/catalog-api:2.6.0-vuln` | Fails the release gate on the vulnerable baseline (2,232 HIGH/CRITICAL CVEs). |
| `DOCKER_BUILDKIT=1 docker build -f Dockerfile.hardened -t localhost:5060/catalog-api:2.6.0 . && docker push localhost:5060/catalog-api:2.6.0` | Builds the multi-stage non-root image (UID 10001, pip stripped) and pushes it to the local registry. |
| `DIGEST=$(docker inspect --format '{{index .RepoDigests 0}}' localhost:5060/catalog-api:2.6.0)` | Captures the immutable `sha256` image digest for scanning, signing, and pinning. |
| `trivy image --severity HIGH,CRITICAL --exit-code 1 "$DIGEST" && trivy image --format cyclonedx --output sbom-cyclonedx.json "$DIGEST"` | Rescans clean (0 HIGH/CRITICAL, exit 0) and generates a 32-component CycloneDX SBOM. |
| `cosign sign --key cosign.key --use-signing-config=false --new-bundle-format=false --tlog-upload=false -y "$DIGEST"` | Signs the immutable digest and pushes the `.sig` artifact to the registry. |
| `cosign attest --key cosign.key --predicate sbom-cyclonedx.json --type cyclonedx --use-signing-config=false --new-bundle-format=false --tlog-upload=false -y "$DIGEST"` | Attaches the signed CycloneDX SBOM in-toto attestation (`.att`) to the digest. |
| `cosign verify --key cosign.pub --new-bundle-format=false --rekor-threshold=0 --private-infrastructure "$DIGEST"` | Verifies the digest signature against `cosign.pub` before deployment. |
| `docker compose -f compose.yaml up -d && curl -sf http://127.0.0.1:18086/health | jq .` | Runs the digest-pinned Catalog API + PostgreSQL 16 stack with `read_only`, `cap_drop: [ALL]`, `no-new-privileges`, and resource limits, proving DB health. |
| `docker exec catalog-api-l26 touch /app/probe.txt` | Verifies the read-only rootfs guardrail (`Read-only file system`, exit 1) while `/tmp` tmpfs remains writable. |

---

## Lesson 27: Why Kubernetes — From One Docker Host to a Self-Healing Cluster (`stage-07/lesson-27/`)

| Command | What it does |
| --- | --- |
| `docker run -d --name catalog-single -p 127.0.0.1:18087:8080 catalog-api:2.7.0 && docker kill catalog-single` | Demonstrates that a killed container on a single Docker host stays `Exited (137)` with no rescheduling. |
| `docker run -d --name catalog-restart --restart unless-stopped -p 127.0.0.1:18087:8080 catalog-api:2.7.0` | Shows how far Docker restart policies go on local process crashes (`RestartCount=1`) before hitting single-host limits. |
| `echo "$(cat kubectl.sha256)  kubectl" | sha256sum -c - && sha256sum -c kind-linux-amd64.sha256sum` | Verifies the pinned `kubectl v1.38.0` and `kind v0.33.0` binary checksums before running the cluster preview. |
| `kind create cluster --name catalog-preview --wait 90s && kind load docker-image catalog-api:2.7.0 catalog-api:2.7.1 --name catalog-preview` | Creates a local Kubernetes cluster in Docker and loads both Catalog API image versions. |
| `kubectl apply -f catalog-deployment.yaml && kubectl rollout status deployment/catalog-api` | Declares a 3-replica Deployment with readiness probes and a stable ClusterIP Service. |
| `kubectl delete pod "$POD" --wait=false && kubectl get pods -l app=catalog-api -w` | Deletes a Pod live and watches the ReplicaSet reconciliation loop self-heal back to 3/3 Running in ~4 seconds. |
| `kubectl scale deployment/catalog-api --replicas=5` | Scales the Deployment declaratively without manual port mapping or proxy edits. |
| `kubectl set image deployment/catalog-api api=catalog-api:2.7.1 && kubectl rollout status deployment/catalog-api && kubectl rollout history deployment/catalog-api` | Performs a zero-downtime rolling update to `2.7.1` and inspects tracked revision history. |
| `kubectl get deploy,rs,svc,pods -l app=catalog-api` | Displays the full declarative object graph (Deployment, ReplicaSets, Service, and Pods). |

## Lesson 28: Kubernetes Architecture — API Server, etcd, Scheduler, Controllers and kubelet (`stage-07/lesson-28/`)

| Command | What it does |
| --- | --- |
| `kind create cluster --config kind-multinode.yaml --wait 120s` | Creates a 3-node local Kubernetes cluster (1 control-plane + 2 workers) for inspecting live architecture components. |
| `kubectl -n kube-system get pods -o wide` | Lists all running control-plane and cluster system Pods (`kube-apiserver`, `etcd`, `kube-scheduler`, `kube-controller-manager`, `coredns`, `kube-proxy`, `kindnet`). |
| `docker exec arch-lab-control-plane ls -la /etc/kubernetes/manifests` | Shows the four static Pod manifests watched directly by `kubelet` on the control-plane node. |
| `kubectl get pods -n kube-system -v=6` | Prints the raw HTTPS REST GET call made by `kubectl` to `kube-apiserver` (`200 OK`). |
| `kubectl get --raw '/readyz?verbose' && kubectl api-resources` | Queries the raw API server readiness checks (`ping`, `etcd`, `informer-sync`) and lists supported API resource types. |
| `kubectl -n kube-system exec etcd-arch-lab-control-plane -- etcdctl --endpoints=https://127.0.0.1:2379 --cacert=/etc/kubernetes/pki/etcd/ca.crt --cert=/etc/kubernetes/pki/etcd/server.crt --key=/etc/kubernetes/pki/etcd/server.key get /registry/deployments/default/catalog-api --keys-only` | Authenticates to `etcd` with its TLS certs and proves where the `catalog-api` Deployment is persisted. |
| `kubectl apply -f unschedulable-pod.yaml && kubectl get events --field-selector involvedObject.name=arch-gpu-pending --sort-by=.lastTimestamp` | Demonstrates a Pod stuck `Pending` and inspects the scheduler's `Warning FailedScheduling` event. |
| `kubectl scale deployment/catalog-api --replicas=4 && kubectl get pod <pod> -o jsonpath='{.metadata.ownerReferences[0].kind}/{.metadata.ownerReferences[0].name}'` | Scales the Deployment across both worker nodes and traces the `Pod -> ReplicaSet -> Deployment` `ownerReferences` chain. |
| `docker exec arch-lab-worker crictl ps && docker exec arch-lab-worker systemctl status kubelet --no-pager` | Inspects live `containerd` containers via CRI and verifies `kubelet` running as a native systemd service on a worker node. |

## Lesson 29: Install kubectl and kind from Scratch and Create a Multi-Node Local Cluster (`stage-07/lesson-29/`)

| Command | What it does |
| --- | --- |
| `curl -fsSLO "https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/kubectl" && curl -fsSLO "https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/kubectl.sha256"` | Downloads the pinned `kubectl v1.38.0` Linux binary and its official SHA-256 digest file. |
| `echo "$(cat kubectl.sha256)  kubectl" | sha256sum -c - && sha256sum -c kind-linux-amd64.sha256sum` | Verifies both downloaded binaries against their official SHA-256 checksums before installation. |
| `sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl && sudo install -o root -g root -m 0755 kind-linux-amd64 /usr/local/bin/kind` | Installs verified `kubectl` and `kind` binaries onto the system `PATH` with safe permissions. |
| `kubectl completion bash > ~/.kube/completion.bash.inc && source ~/.kube/completion.bash.inc && alias k=kubectl && complete -o default -F __start_kubectl k` | Enables `kubectl` bash tab-completion and binds the short `k` alias with completion. |
| `kind create cluster --config kind-config.yaml --wait 120s` | Creates a 3-node local Kubernetes cluster (`dev-cluster`) with pinned `kindest/node:v1.37.0` and `extraPortMappings`. |
| `kind get clusters && kubectl cluster-info && kubectl get nodes -o wide && kubectl config view --minify && docker ps` | Inspects the running cluster, active `kind-dev-cluster` kubeconfig context, and underlying Docker node containers. |
| `kind load docker-image catalog-api:2.9.0 --name dev-cluster && kubectl apply -f catalog-nodeport.yaml && curl -sf http://127.0.0.1:18089/health` | Loads a local Docker image into node `containerd`, deploys it, and verifies HTTP reachability through `extraPortMappings`. |
| `kind export kubeconfig --name dev-cluster` | Restores the active kubeconfig context when `kubectl` falls back to `localhost:8080`. |
| `kind delete cluster --name dev-cluster && kind create cluster --config kind-config.yaml --wait 120s` | Cleanly tears down and recreates a fresh 3-node cluster from the Git-tracked config file. |

## Lesson 30: minikube, k3s and Docker Desktop Kubernetes: Comparing Local Clusters (`stage-07/lesson-30/`)

- `curl -fsSL -o minikube-linux-amd64 https://github.com/kubernetes/minikube/releases/download/v1.39.0/minikube-linux-amd64 && echo "$(cat minikube-linux-amd64.sha256)  minikube-linux-amd64" | sha256sum -c -`: Downloads pinned minikube v1.39.0 and verifies its official SHA-256 digest before installing to `/usr/local/bin/minikube`.
- `grep 'k3d-linux-amd64$' k3d-checksums.txt | sed 's|_dist/||' | sha256sum -c -`: Strips the release archive's `_dist/` path prefix so `sha256sum -c` verifies the downloaded `k3d-linux-amd64` v5.9.0 binary cleanly.
- `minikube start --driver=docker --profile=mk-lab --cni=bridge --container-runtime=containerd --memory=2200mb --cpus=2`: Boots a named minikube Docker-driver profile on Kubernetes v1.37.0 with bridge CNI and containerd.
- `minikube addons enable metrics-server -p mk-lab && minikube addons enable dashboard -p mk-lab && minikube dashboard --url -p mk-lab`: Enables built-in addons and launches the local dashboard proxy URL.
- `minikube image load catalog-api:3.0.0 -p mk-lab && kubectl apply -f catalog-deployment.yaml && minikube service catalog-api --url -p mk-lab`: Loads the local image into minikube's containerd, deploys the 2-replica Catalog API, and prints its NodePort URL (`http://192.168.49.2:30080`).
- `k3d cluster create k3s-lab --agents 1 --port "18090:80@loadbalancer" --k3s-arg "--flannel-backend=host-gw@server:*" --wait`: Creates a 2-node k3s cluster (1 server + 1 agent + nginx `serverlb`) with built-in Traefik ingress and `local-path` StorageClass.
- `docker save catalog-api:3.0.0 -o /tmp/catalog-api-3.0.0.tar && k3d image import /tmp/catalog-api-3.0.0.tar -c k3s-lab`: Imports the local image archive into every k3d node's containerd runtime.
- `docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}\t{{.PIDs}}"`: Captures real CPU, RAM, and PID counts for apples-to-apples cluster comparison.
- `minikube delete -p mk-lab && k3d cluster delete k3s-lab && kind delete cluster --name kind-bench`: Tears down every local cluster cleanly so zero containers remain.

## Lesson 31: kubectl Fluency, Namespaces, Labels, API Resources and the Headlamp UI (`stage-07/lesson-31/`)

- `kubectl config get-contexts && kubectl config current-context`: Lists kubeconfig contexts and prints the active context (`kind-fluency`) and its default namespace.
- `kubectl api-resources`: Prints every resource name the API server supports, along with its shortname, API version, and whether it is namespaced.
- `kubectl get pods -o wide && kubectl describe deployment catalog-api && kubectl explain pod.spec.containers.image`: Compares wide table output (Pod IP + node), plain-English object state and Events, and inline API field documentation.
- `kubectl get pods -l app=catalog-api -o jsonpath='{range .items[*]}{.metadata.name}{" "}{.status.podIP}{" "}{.status.phase}{"\n"}{end}'`: Extracts exact Pod fields with JSONPath for scripts, alongside `-o custom-columns` for custom tables.
- `kubectl create namespace catalog-dev && kubectl config set-context --current --namespace=catalog-dev`: Creates the `catalog-dev` namespace and sets it as the default namespace on the active context.
- `kubectl label pods -n catalog-dev -l app=catalog-api tier=backend env=dev && kubectl get pods -n catalog-dev -l tier=backend --show-labels`: Labels running Pods and filters them with a label selector (`-l`) while displaying all labels.
- `kubectl annotate deployment catalog-api -n catalog-dev owner=catalog-team note='fluency lab'`: Stores non-identifying metadata on the Deployment without affecting label selectors.
- `kubectl patch deployment catalog-api -n catalog-dev --type=merge -p '{"spec":{"replicas":3}}'`: Applies a targeted merge patch to scale replicas live, followed by `kubectl edit` to edit the live YAML.
- `kubectl diff -n catalog-dev -f catalog-deploy-only.yaml && kubectl apply --dry-run=server -n catalog-dev -f catalog-deploy-only.yaml`: Previews exact server-side diffs (exit 1 when differences exist) and validates manifests on the API server without persisting changes.
- `kubectl -n kube-system create serviceaccount headlamp-admin && kubectl create clusterrolebinding headlamp-admin --clusterrole=cluster-admin --serviceaccount=kube-system:headlamp-admin && kubectl apply -f headlamp-v0.47.0.yaml && kubectl -n kube-system port-forward svc/headlamp 18081:80 && kubectl create token headlamp-admin -n kube-system --duration=24h`: Installs pinned Headlamp `v0.47.0`, forwards local port `18081` to the Headlamp Service, and generates a fresh authentication token for the browser UI.

## Lesson 32: A Troubleshooting Method: Start from the Symptom and Follow the Evidence (`stage-07/lesson-32/`)

- `kubectl -n troubleshoot get pods`: Shows the healthy baseline, two Catalog API replicas `1/1 Running`, and later the failing Pod status (`ImagePullBackOff` or `CrashLoopBackOff`).
- `kubectl -n troubleshoot get service catalog-api`: Shows the ClusterIP Service `catalog-api` at `10.96.131.20`.
- `kubectl -n troubleshoot get endpoints catalog-api`: Lists `10.244.0.10:8080,10.244.0.11:8080` when the selector matches, or `<none>` when it does not.
- `kubectl -n troubleshoot apply -f catalog-bad-image-deploy.yaml`: Rolls the Deployment to missing tag `catalog-api:3.1.9`. The new Pod reaches `ImagePullBackOff` while the old replicas stay Running.
- `kubectl -n troubleshoot describe pod POD`: Prints the event timeline. For the pull failure: Scheduled, Failed to pull `catalog-api:3.1.9`, ErrImagePull, ImagePullBackOff. For the crash: Pulled, Started, Back-off restarting failed container.
- `kubectl -n troubleshoot apply -f catalog-crash-deploy.yaml`: Starts a container that prints `catalog failed to load config` and exits 1, which becomes `CrashLoopBackOff`.
- `kubectl -n troubleshoot logs POD` and `kubectl -n troubleshoot logs POD --previous`: Print `catalog failed to load config` from the current and previous crashed container.
- `kubectl -n troubleshoot apply -f catalog-deploy-only.yaml`: Restores image `catalog-api:3.1.0` and the original command so both replicas return to Running.
- `kubectl -n troubleshoot apply -f catalog-service-bad-selector.yaml`: Sets the Service selector to `app=catalog-api-v2`. Pods stay Running and labeled `app=catalog-api`, and endpoints become empty.
- `kubectl -n troubleshoot describe service catalog-api`: Shows `Selector: app=catalog-api-v2` and an empty Endpoints line.
- `kubectl -n troubleshoot get pods --show-labels`: Shows the Pod label `app=catalog-api`, which does not match the broken selector.
- `kubectl -n troubleshoot apply -f catalog-service.yaml`: Restores selector `app=catalog-api` and endpoints `10.244.0.10:8080,10.244.0.11:8080`.

## Lesson 33: Troubleshooting Drill: kubeconfig, Contexts, Wrong Namespace and kubectl Errors (stage-07/lesson-33/)

- echo of KUBECONFIG: Prints /tmp/l31-kubeconfig, the kubeconfig for the fluency kind cluster.
- kubectl config get-contexts: Lists context kind-fluency. The star marks it current, and the NAMESPACE column is catalog-dev.
- kubectl config current-context: Prints kind-fluency.
- kubectl config view --minify: Prints only the active cluster, context, and user. The server is https://127.0.0.1:37159, and the context joins cluster kind-fluency, user kind-fluency, and namespace catalog-dev.
- kubectl get pods: With no namespace flag, lists the catalog-dev Pods catalog-api-74c4ffcfcd-g7z9p and catalog-api-74c4ffcfcd-trcnt.
- KUBECONFIG=/tmp/l33-missing-kubeconfig kubectl get pods: The file does not exist, so kubectl falls back to localhost:8080 and prints that the connection to localhost:8080 was refused.
- kubectl config use-context kind-missing: Prints that no context exists with the name kind-missing. The current context stays kind-fluency.
- kubectl get pods -n troubleshoot: Lists catalog-api-74c4ffcfcd-8rrr4 and catalog-api-74c4ffcfcd-s5q4r.
- kubectl get pods -n troubleshoot-lab: Prints no resources found in troubleshoot-lab namespace, and exits 0. kubectl get namespaces shows troubleshoot and does not show troubleshoot-lab.
- kubectl get podss: Prints that the server doesn't have a resource type podss. kubectl api-resources shows the real resource name pods, short name po.
- kubectl get pod catalog-api -n troubleshoot: Prints pods catalog-api not found, because Pod names include the ReplicaSet hash and a suffix.
- kubectl get deployment catalog-api -n troubleshoot: Succeeds, because the Deployment itself is named catalog-api.

## Lesson 34: Pods Explained: YAML Manifests, kubectl apply, describe and the Pod Lifecycle (`stage-08/lesson-34/`)

- `nl -ba catalog-pod.yaml`: Shows the Pod manifest with line numbers. `apiVersion: v1` is the core API, `kind: Pod` selects a Pod, `metadata.name` is `catalog-pod`, and `metadata.namespace` is `pods-lab`. The container image is `catalog-api:3.1.0`, `imagePullPolicy: IfNotPresent` uses the image already on the node when it is present, and `containerPort: 8080` documents the listen port without publishing it.
- `kubectl apply -f catalog-pod.yaml`: Sends the manifest to the API server. When the Pod does not exist yet, the reply is `pod/catalog-pod created`.
- `kubectl get pods -n pods-lab -o wide`: Lists `catalog-pod` as ready `1/1`, status `Running`, restarts `0`, IP `10.244.0.30`, on node `fluency-control-plane`.
- `kubectl describe pod catalog-pod -n pods-lab`: Prints the stored spec and live status together, including QoS class `BestEffort` and events Scheduled, Pulled, Created and Started.
- `kubectl get pod catalog-pod -n pods-lab -o yaml`: Shows the stored object, including `restartPolicy: Always` and `status.phase: Running`.

## Lesson 35: Multi-Container Pods: Init Containers, Sidecars and Shared Volumes (`stage-08/lesson-35/`)

- `nl -ba catalog-multi.yaml`: Shows the multi-container Pod manifest. `shared-data` is an `emptyDir`. `prepare-catalog` is an init container that writes `catalog-ready` and `prepared-by-init`, then exits. `log-sidecar` is an init container with `restartPolicy: Always`, which keeps it running as a sidecar and appends a UTC timestamp to `sidecar.log` every five seconds. `catalog-api` is the application container, image `catalog-api:3.1.0`, `containerPort: 8080`. All three mount `shared-data` at `/data`.
- `kubectl apply -f catalog-multi.yaml`: Sends the manifest to the API server. When this manifest is already applied, the reply is `pod/catalog-multi configured`.
- `kubectl get pods -n pods-lab -o wide`: Lists `catalog-multi` as ready `2/2`, status `Running`, restarts `0`, IP `10.244.0.33`, on node `fluency-control-plane`. Ready `2/2` counts `catalog-api` and `log-sidecar`. `catalog-pod` stays ready `1/1` at `10.244.0.30`.
- `kubectl describe pod catalog-multi -n pods-lab`: Shows `prepare-catalog` Terminated with reason Completed and exit code 0, `log-sidecar` Running under Init Containers, `catalog-api` Running, and `shared-data` as an EmptyDir.
- `kubectl exec catalog-multi -n pods-lab -c catalog-api -- cat /data/init.txt`: Prints `prepared-by-init`, written by the init container before `catalog-api` started.
- `kubectl exec catalog-multi -n pods-lab -c catalog-api -- cat /data/status.txt`: Prints `catalog-ready`.
- `kubectl exec catalog-multi -n pods-lab -c catalog-api -- cat /data/sidecar.log`: Prints the UTC timestamps written by `log-sidecar` into the shared volume.

## Lesson 36: ReplicaSets and Deployments: Desired State, Self-Healing and Rolling Updates (`stage-08/lesson-36/`)

- `nl -ba catalog-deploy.yaml`: Shows the Deployment manifest with line numbers. `apiVersion: apps/v1` is the apps API, `kind: Deployment` manages replicas, `metadata.name` is `catalog`, and `metadata.namespace` is `pods-lab`. `spec.replicas: 2` is the desired count. The selector `app: catalog` must match the Pod template labels. The container image starts as `catalog-api:3.1.0`.
- `kubectl apply -f catalog-deploy.yaml`: Sends the Deployment to the API server. When the Deployment does not exist yet, the reply is `deployment.apps/catalog created`.
- `kubectl rollout status deployment/catalog -n pods-lab`: Waits until the desired replicas are available, then reports that the Deployment successfully rolled out.
- `kubectl get deploy,rs,pods -n pods-lab -o wide`: Shows the three layers together. The Deployment is ready `2/2`, the ReplicaSet has desired `2`, and the two catalog Pods are each ready `1/1` and `Running`.
- `kubectl delete pod <one-catalog-pod> -n pods-lab`: Removes one Pod. The ReplicaSet creates a replacement with a new name, and the Deployment returns to ready `2/2`.
- `kubectl set image deployment/catalog catalog-api=catalog-api:3.2.0 -n pods-lab`: Changes the Pod template image. The new ReplicaSet `catalog-6d79cf7cf7` scales to desired `2`, and the old ReplicaSet `catalog-7857c6c9d8` scales to desired `0`.
- `kubectl rollout history deployment/catalog -n pods-lab`: Lists revision `1` and revision `2`.
- `kubectl describe deployment catalog -n pods-lab`: Shows strategy `RollingUpdate`, `25% max unavailable`, `25% max surge`, image `catalog-api:3.2.0`, and revision `2`.

## Lesson 37: Jobs, CronJobs, DaemonSets and StatefulSets: Choosing the Right Workload (`stage-08/lesson-37/`)

- `nl -ba catalog-job.yaml`: Shows the Job manifest with line numbers. `apiVersion: batch/v1` is the batch API, `kind: Job` runs a task to completion, `metadata.name` is `catalog-report`, and `metadata.namespace` is `pods-lab`. `spec.backoffLimit: 2` is how many times the Job may retry a failed Pod. `restartPolicy: Never` means a failed container is not restarted inside the same Pod. The container prints `catalog report complete` and exits.
- `kubectl apply -f catalog-job.yaml`: Creates the Job. The reply is `job.batch/catalog-report created`.
- `kubectl get jobs -n pods-lab`: Shows `catalog-report` with completions `1/1` after the Pod finishes.
- `kubectl get pods -n pods-lab`: Shows the Job Pod with status `Completed`, not `Running`.
- `kubectl logs job/catalog-report -n pods-lab`: Prints `catalog report complete`.
- `nl -ba catalog-cronjob.yaml`: Shows `kind: CronJob`, name `catalog-nightly`, schedule `*/5 * * * *`, and `concurrencyPolicy: Forbid`. The schedule means every five minutes. Forbid means a new run does not start while the previous run is still active.
- `kubectl apply -f catalog-cronjob.yaml`: Creates the CronJob. The reply is `cronjob.batch/catalog-nightly created`.
- `kubectl get cronjobs -n pods-lab`: Shows the schedule, suspend `False`, and active `0` before the next scheduled run.
- `kubectl create job catalog-nightly-manual --from=cronjob/catalog-nightly -n pods-lab`: Creates one Job from the CronJob without waiting for the clock.
- `kubectl logs job/catalog-nightly-manual -n pods-lab`: Prints `catalog nightly report complete`.
- `kubectl apply -f catalog-daemonset.yaml`: Creates DaemonSet `catalog-node-agent`.
- `kubectl get daemonsets -n pods-lab`: Shows desired `1`, current `1`, and ready `1`, because this cluster has one node.
- `kubectl apply -f catalog-statefulset.yaml`: Creates headless Service `catalog-state` and StatefulSet `catalog-state`.
- `kubectl get statefulsets -n pods-lab`: Shows `catalog-state` ready `2/2`.
- `kubectl get pods -n pods-lab -l app=catalog-state -o wide`: Shows stable names `catalog-state-0` and `catalog-state-1`.

## Lesson 38: ConfigMaps: Externalize Configuration as Environment Variables and Files (`stage-08/lesson-38/`)

- `nl -ba catalog-configmap.yaml`: Shows the ConfigMap manifest with line numbers. `apiVersion: v1` is the core API, `kind: ConfigMap` stores configuration, `metadata.name` is `catalog-config`, and `metadata.namespace` is `pods-lab`. The data keys are `APP_VERSION` `3.8.0`, `CATALOG_MODE` `training`, and the literal block `catalog.properties`.
- `kubectl apply -f catalog-configmap.yaml`: Creates the ConfigMap. The reply is `configmap/catalog-config created`.
- `kubectl get configmaps -n pods-lab`: Shows `catalog-config` with `DATA 3`, because the ConfigMap has three keys.
- `kubectl get configmap catalog-config -n pods-lab -o yaml`: Shows the stored data, including `APP_VERSION: 3.8.0` and the three lines inside `catalog.properties`.
- `kubectl describe configmap catalog-config -n pods-lab`: Shows the same keys and `Events: <none>`.
- `kubectl apply -f catalog-config-env.yaml`: Creates Pod `catalog-config-env`. `envFrom` with `configMapRef` name `catalog-config` loads every ConfigMap key as an environment variable.
- `kubectl exec catalog-config-env -n pods-lab -- printenv APP_VERSION`: Prints `3.8.0`, not the image default `3.0.0`.
- `kubectl exec catalog-config-env -n pods-lab -- printenv CATALOG_MODE`: Prints `training`.
- `kubectl exec catalog-config-env -n pods-lab -- wget -qO- http://127.0.0.1:8080/health`: Returns JSON whose version field is `3.8.0`.
- `kubectl apply -f catalog-config-file.yaml`: Creates Pod `catalog-config-file`, which mounts ConfigMap `catalog-config` at `/etc/catalog` read only.
- `kubectl exec catalog-config-file -n pods-lab -- ls -la /etc/catalog`: Shows each key as a file, including `APP_VERSION`, `CATALOG_MODE`, and `catalog.properties`.
- `kubectl exec catalog-config-file -n pods-lab -- cat /etc/catalog/catalog.properties`: Prints `service=catalog-api`, `mode=training`, and `version=3.8.0`.
- `kubectl exec catalog-config-file -n pods-lab -- printenv APP_VERSION`: Prints `3.0.0`, because mounting files does not also create environment variables.
- `kubectl describe pod catalog-config-env -n pods-lab`: Shows `Environment Variables from: catalog-config ConfigMap Optional: false`.
- `kubectl describe pod catalog-config-file -n pods-lab`: Shows `/etc/catalog from catalog-config (ro)`.


## Lesson 47 policy cluster

Lesson 47 uses a separate kind cluster named policy because kindnet on fluency did not enforce NetworkPolicy on this host. The hub and this course do not require a specific CNI. The curriculum pins Cilium v1.20.6 and Calico v3.33.1 as options.

kindnet accepted default deny, but the clients still reached catalog. kindnet logged failures reading /proc/net/netfilter/nfnetlink_queue. This kernel has BPF and nftables, but not CONFIG_IP_SET, CONFIG_VXLAN, CONFIG_GENEVE, or CONFIG_NETFILTER_XT_TARGET_CT. Calico v3.33.1 did not become ready because ipset returned Invalid argument.

Create policy with stage-09/lesson-47/kind-policy.yaml (disableDefaultCNI: true, pod subnet 192.168.0.0/16) and install stage-09/lesson-47/cilium-v1.20.6.yaml. Cilium uses native routing on this single-node cluster, with iptables rule installation and the L7 proxy disabled. Leave the fluency cluster and the Lesson 46 Gateway setup unchanged. Details are in stage-09/lesson-47/SETUP_POLICY_CLUSTER.md.


## Lesson 48 TLS with cert-manager

Lesson 48 stays on the fluency cluster and the Lesson 46 Gateway catalog-gateway in routing-lab. Install the pinned cert-manager v1.22.0 manifest, then enable Gateway API support on the controller. That argument is not in the default manifest.

```bash
kubectl apply -f stage-09/lesson-48/cert-manager-v1.22.0.yaml
kubectl -n cert-manager patch deploy cert-manager --type json \
  -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--enable-gateway-api"}]'
kubectl get pods -n cert-manager
```

The selfsigned ClusterIssuer signs the CA Certificate catalog-ca. The ClusterIssuer catalog-ca then signs catalog-tls for catalog.example.com. cert-manager stores the result in Secret catalog-tls, type kubernetes.io/tls, with keys ca.crt, tls.crt, and tls.key.

```bash
kubectl apply -f stage-09/lesson-48/selfsigned-clusterissuer.yaml
kubectl apply -f stage-09/lesson-48/ca-certificate.yaml
kubectl apply -f stage-09/lesson-48/ca-clusterissuer.yaml
kubectl apply -f stage-09/lesson-48/catalog-certificate.yaml
kubectl get clusterissuer
kubectl get certificate -A
```

Add the HTTPS listener with certificateRefs naming catalog-tls. Bind catalog-routing to the https listener, and bind catalog-http-redirect to the http listener. The redirect filter uses scheme https and status code 301.

```bash
kubectl apply -f stage-09/lesson-48/catalog-gateway-https.yaml
kubectl apply -f stage-09/lesson-48/catalog-routing-https.yaml
kubectl apply -f stage-09/lesson-48/catalog-http-redirect.yaml
```

The proxy Service ClusterIP is 10.96.233.136 and publishes node ports 30669 for HTTP and 32754 for HTTPS. catalog-client has no curl. Prove TLS with curl on the kind node:

```bash
kubectl get secret catalog-tls -n routing-lab -o jsonpath='{.data.ca\.crt}' | base64 -d > catalog-ca.crt
docker cp catalog-ca.crt fluency-control-plane:/catalog-ca.crt
docker exec fluency-control-plane curl -sS -D - --cacert /catalog-ca.crt \
  --resolve catalog.example.com:443:10.96.233.136 https://catalog.example.com/
# HTTP/2 200
docker exec fluency-control-plane curl -sv --cacert /catalog-ca.crt \
  --resolve catalog.example.com:443:10.96.233.136 https://catalog.example.com/ -o /dev/null
# issuer CN=catalog-lab-ca, subjectAltName catalog.example.com, SSL certificate verify ok
docker exec fluency-control-plane curl -sS -D - -o /dev/null \
  --resolve catalog.example.com:80:10.96.233.136 http://catalog.example.com/
# HTTP/1.1 301 Moved Permanently
# location: https://catalog.example.com/
```

A wget from catalog-client to the Service DNS name was reset, because the HTTPS listener hostname is catalog.example.com. curl --resolve sends that server name.

Renewal: catalog-tls was first issued at revision 1 with duration 24h and renewBefore 8h. Setting renewBefore to 23h59m moved renewalTime to one minute after issuance. cert-manager renewed the certificate, revision became 2, and CertificateRequest catalog-tls-2 was created. renewBefore was then restored to 8h.

From the host, HTTP on node port 30669 returns 301, but location includes port 30669. Following that location fails because 30669 is the HTTP listener. The redirect from the ClusterIP does not add that port.

## Lesson 49 Milestone 5: TLS Gateway with NetworkPolicies

Lesson 49 runs the catalog, the TLS Gateway, and the NetworkPolicies on one kind cluster, `policy`. Fluency's kindnet did not enforce NetworkPolicy on this host. Cilium v1.20.6 native routing enforces it and does not need VXLAN or Geneve, which this kernel lacks. Gateway API v1.7.1, Envoy Gateway v1.10.1, and cert-manager v1.22.0 are installed on the same policy cluster.

```bash
export KUBECONFIG=/tmp/l47-kubeconfig
kubectl -n kube-system get ds cilium
kubectl -n kube-system get cm cilium-config -o jsonpath='{.data.routing-mode}'; echo
# native
kubectl -n kube-system get cm kube-proxy -o jsonpath='{.data.config\.conf}' | grep -E '^mode:'
# mode: nftables
```

On this host, kube-proxy uses nftables because iptables mode failed: the kernel lacks the statistic match. Catalog Pods listen on TCP 8080. The Services `catalog-api` and `catalog-canary` expose port 80 and forward to 8080.

The Gateway `catalog-gateway` has an HTTPS listener on port 443 for `catalog.example.com`. It terminates TLS with the `catalog-tls` Secret issued by cert-manager. `catalog-routing` attaches to the HTTPS listener and splits requests 80/20 between `catalog-api` and `catalog-canary`. `catalog-http-redirect` attaches to the HTTP listener and returns 301 to HTTPS.

```bash
kubectl apply -f stage-09/lesson-49/default-deny.yaml
kubectl apply -f stage-09/lesson-49/allow-dns.yaml
kubectl apply -f stage-09/lesson-49/allow-gateway.yaml
kubectl get networkpolicy -n routing-lab
```

- `default-deny.yaml`: the empty `podSelector` selects every Pod in `routing-lab`. `policyTypes` includes Ingress and Egress, and no rules allow traffic.
- `allow-dns.yaml`: permits egress from every Pod in `routing-lab` to kube-system Pods labeled `k8s-app=kube-dns`, on UDP and TCP 53.
- `allow-gateway.yaml`: selects `catalog-api` and `catalog-canary`. The single `from` item combines the namespace `envoy-gateway-system` with Pods labeled `app.kubernetes.io/component=proxy`, so both must match. Only TCP 8080 is allowed. The proxy is outside `routing-lab`, so that namespace's egress deny does not apply to the proxy.

The recorded lab used proxy ClusterIP 10.96.109.213 and catalog Pod IP 192.168.0.102. The commands below read the current addresses.

```bash
GW=$(kubectl -n envoy-gateway-system get svc -o jsonpath='{range .items[?(@.spec.type=="LoadBalancer")]}{.spec.clusterIP}{end}')
POD=$(kubectl -n routing-lab get pod -l app=catalog-api -o jsonpath='{.items[0].metadata.name}')
POD_IP=$(kubectl -n routing-lab get pod "$POD" -o jsonpath='{.status.podIP}')
kubectl get secret catalog-tls -n routing-lab -o jsonpath='{.data.ca\.crt}' | base64 -d > /tmp/catalog-ca.crt
docker cp /tmp/catalog-ca.crt policy-control-plane:/catalog-ca.crt

docker exec policy-control-plane curl -sS -D - --cacert /catalog-ca.crt   --resolve catalog.example.com:443:$GW https://catalog.example.com/
# HTTP/2 200

kubectl exec -n routing-lab untrusted -- nslookup catalog-api.routing-lab.svc.cluster.local
# resolves catalog-api
kubectl exec -n routing-lab untrusted -- wget -T 4 -O - http://catalog-api/
# download timed out
kubectl exec -n routing-lab untrusted -- wget -T 4 -O - http://$POD_IP:8080/
# download timed out

docker exec policy-control-plane curl -sS -D - -o /dev/null   --resolve catalog.example.com:80:$GW http://catalog.example.com/
# HTTP/1.1 301 Moved Permanently
# location: https://catalog.example.com/
docker exec policy-control-plane curl -sS -L -D - --cacert /catalog-ca.crt   --resolve catalog.example.com:80:$GW --resolve catalog.example.com:443:$GW http://catalog.example.com/
# 301, then HTTP/2 200
```


## Lesson 50 Troubleshooting Drill: Service, DNS, Gateway, TLS and NetworkPolicy Failures

Lesson 50 uses the Lesson 49 policy cluster. Apply one fault, record the symptom, diagnose the object that owns it, restore the original manifest, and confirm the baseline before the next fault.

```bash
export KUBECONFIG=/tmp/l47-kubeconfig
GW=10.96.109.213
docker exec policy-control-plane curl -sS -w ' http=%{http_code}\n' --cacert /catalog-ca.crt --resolve catalog.example.com:443:$GW https://catalog.example.com/
# HTTP 200
kubectl exec -n routing-lab untrusted -- nslookup catalog-api.routing-lab.svc.cluster.local
# Address: 10.96.87.213
```

### Fault 1: Service selector

`faults/01-service-selector.yaml` sets the catalog-api selector to `app=catalog-missing`. The Pods stay Running with `app=catalog-api`, but the Service has no endpoints.

```bash
kubectl apply -f stage-09/lesson-50/faults/01-service-selector.yaml
docker exec policy-control-plane curl -sS -w ' http=%{http_code}\n' --cacert /catalog-ca.crt --resolve catalog.example.com:443:$GW https://catalog.example.com/
# http=503, and a request that reaches the canary can still be http=200
kubectl describe svc catalog-api -n routing-lab
# Selector: app=catalog-missing
# Endpoints: <none>
kubectl get endpointslice -n routing-lab -l kubernetes.io/service-name=catalog-api
# no endpoints
kubectl get pods -n routing-lab -l app=catalog-api --show-labels
kubectl apply -f stage-09/lesson-50/catalog-service.yaml
```

The route splits traffic 80/20, so one successful canary response does not prove the catalog Service has endpoints.

### Fault 2: DNS policy

`faults/02-dns-policy.yaml` changes the allow-dns destination Pod selector to `k8s-app=kube-dns-missing`.

```bash
kubectl apply -f stage-09/lesson-50/faults/02-dns-policy.yaml
kubectl exec -n routing-lab untrusted -- nslookup catalog-api.routing-lab.svc.cluster.local
# connection timed out; no servers could be reached
docker exec policy-control-plane curl -sS -w ' http=%{http_code}\n' --cacert /catalog-ca.crt --resolve catalog.example.com:443:$GW https://catalog.example.com/
# http=200
kubectl get pods -n kube-system -l k8s-app=kube-dns --show-labels
kubectl describe networkpolicy allow-dns -n routing-lab
kubectl apply -f stage-09/lesson-50/allow-dns.yaml
```

HTTPS by address still works, so the failure is name resolution, not the Gateway.

### Fault 3: HTTPRoute sectionName

`faults/03-gateway-route.yaml` sets `sectionName: https-missing`.

```bash
kubectl apply -f stage-09/lesson-50/faults/03-gateway-route.yaml
docker exec policy-control-plane curl -sS -D - --cacert /catalog-ca.crt --resolve catalog.example.com:443:$GW https://catalog.example.com/
# HTTP/2 404
kubectl get httproute catalog-routing -n routing-lab -o jsonpath='{.spec.parentRefs}{"\n"}'
kubectl get httproute catalog-routing -n routing-lab -o jsonpath='{range .status.parents[*]}{range .conditions[*]}{.type}={.status} {.reason}{"\n"}{end}{end}'
# Accepted=False NoMatchingParent
kubectl get gateway catalog-gateway -n routing-lab -o jsonpath='{range .spec.listeners[*]}{.name} {.port} {.protocol}{"\n"}{end}'
# http 80 HTTP
# https 443 HTTPS
kubectl apply -f stage-09/lesson-50/catalog-routing-https.yaml
```

### Fault 4: TLS Secret reference

`faults/04-tls-secret.yaml` sets the HTTPS listener certificate reference to `catalog-tls-missing`.

```bash
kubectl apply -f stage-09/lesson-50/faults/04-tls-secret.yaml
docker exec policy-control-plane curl -sv --max-time 8 --cacert /catalog-ca.crt --resolve catalog.example.com:443:$GW https://catalog.example.com/ -o /dev/null
# Connection refused
docker exec policy-control-plane sh -c 'echo | openssl s_client -connect 10.96.109.213:443 -servername catalog.example.com 2>&1' | head -12
kubectl get gateway catalog-gateway -n routing-lab -o jsonpath='{.status.listeners}'
# HTTPS listener ResolvedRefs=False InvalidCertificateRef
kubectl get certificate,secret,certificaterequest -n routing-lab
# certificate catalog-tls Ready; certificaterequest catalog-tls-1 approved and Ready
kubectl apply -f stage-09/lesson-50/catalog-gateway-https.yaml
```

A Ready Certificate does not help if the listener names a different Secret. This cluster did not need an Order object for that diagnosis.

### Fault 5: NetworkPolicy source namespace

`faults/05-networkpolicy.yaml` sets the allow-gateway namespace selector to `envoy-missing`.

```bash
kubectl apply -f stage-09/lesson-50/faults/05-networkpolicy.yaml
docker exec policy-control-plane curl -sS --max-time 6 -w ' http=%{http_code}\n' --cacert /catalog-ca.crt --resolve catalog.example.com:443:$GW https://catalog.example.com/
# timeout, http=000
docker exec policy-control-plane curl -sS -D - -o /dev/null --resolve catalog.example.com:80:$GW http://catalog.example.com/
# HTTP/1.1 301
kubectl describe networkpolicy allow-gateway -n routing-lab
kubectl get ns envoy-gateway-system --show-labels
kubectl apply -f stage-09/lesson-50/allow-gateway.yaml
```

After each restore, HTTPS returned 200. At the end, the Service selector was `app=catalog-api`, allow-dns selected `kube-dns`, catalog-routing used `sectionName: https`, the HTTPS listener referenced `catalog-tls`, and allow-gateway selected `envoy-gateway-system` and the proxy component.

## Lesson 51 PersistentVolumes, PersistentVolumeClaims, StorageClasses and Access Modes

Lesson 51 uses the fluency kind cluster. The default StorageClass is `standard`: provisioner `rancher.io/local-path`, reclaim policy Delete, volume binding mode WaitForFirstConsumer.

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-10/lesson-51
kubectl get storageclass
# standard (default)   rancher.io/local-path   Delete   WaitForFirstConsumer
kubectl get pods -n local-path-storage
# local-path-provisioner Running
kubectl apply -f namespace.yaml
```

### Dynamic claim waits for a consumer

`dynamic-pvc.yaml` creates `catalog-data`: 1Gi, ReadWriteOnce, StorageClass `standard`. With WaitForFirstConsumer, the claim stays Pending until a Pod uses it.

```bash
kubectl apply -f dynamic-pvc.yaml
kubectl get pvc -n storage-lab
# catalog-data   Pending   standard
kubectl describe pvc catalog-data -n storage-lab
# Normal  WaitForFirstConsumer  waiting for first consumer to be created before binding
kubectl get pv
# No resources found
```

### Bind the claim, write data, and delete the Pod

`dynamic-pod.yaml` creates `catalog-writer`, which mounts `catalog-data` at `/data`.

```bash
kubectl apply -f dynamic-pod.yaml
kubectl get pvc,pv -n storage-lab
# catalog-data Bound, 1Gi, RWO, reclaim Delete, standard
kubectl get pod catalog-writer -n storage-lab -o wide
# Running on fluency-control-plane
kubectl exec -n storage-lab catalog-writer -- sh -c 'echo catalog-orders-v1 > /data/orders.txt && cat /data/orders.txt'
# catalog-orders-v1
kubectl delete pod catalog-writer -n storage-lab --wait=true
kubectl get pvc catalog-data -n storage-lab
# catalog-data stays Bound
kubectl apply -f dynamic-pod.yaml
kubectl exec -n storage-lab catalog-writer -- cat /data/orders.txt
# catalog-orders-v1
```

The file is stored on the PersistentVolume, so deleting the Pod does not delete it.

### Access modes

ReadWriteOnce (RWO) mounts read-write on one node. ReadOnlyMany (ROX) mounts read-only on many nodes. ReadWriteMany (RWX) mounts read-write on many nodes. ReadWriteOncePod (RWOP) mounts read-write on one Pod.

```bash
kubectl apply -f rwx-pvc.yaml -f rox-pvc.yaml -f rwop-pvc.yaml
kubectl get pvc -n storage-lab
# shared-rwx, shared-rox and single-rwop stay Pending before a consumer
kubectl apply -f access-mode-pods.yaml
kubectl get pvc -n storage-lab
# single-rwop Bound RWOP
# shared-rwx Pending
# shared-rox Pending
kubectl describe pvc shared-rwx -n storage-lab
kubectl describe pvc shared-rox -n storage-lab
# ProvisioningFailed: NodePath only supports ReadWriteOnce and ReadWriteOncePod (1.22+) access modes
```

On this kind cluster, local-path supports RWO and RWOP. It does not support RWX or ROX.

### Static PersistentVolume and claim

`static-pv.yaml` creates `catalog-static-pv`: 1Gi, RWO, Retain, StorageClass `manual`, hostPath `/var/local/catalog-static`. `static-pvc.yaml` asks for the same class, size and access mode.

```bash
kubectl apply -f static-pv.yaml
kubectl get pv catalog-static-pv
# Available, Retain, manual
kubectl apply -f static-pvc.yaml
kubectl get pv,pvc -n storage-lab
# catalog-static Bound to catalog-static-pv
kubectl describe pv catalog-static-pv
# Claim: storage-lab/catalog-static
kubectl describe pvc catalog-static -n storage-lab
# Volume: catalog-static-pv
```

No Pod is required, because the static volume already exists.

### Reclaim policies

```bash
kubectl apply -f retain-sc.yaml
kubectl get storageclass
# local-path-retain   Retain   WaitForFirstConsumer
# standard            Delete   WaitForFirstConsumer
kubectl apply -f retain-pvc.yaml -f retain-pod.yaml
kubectl exec -n storage-lab catalog-retain -- sh -c 'echo retain-me > /data/keep.txt && cat /data/keep.txt'
# retain-me
kubectl delete pod catalog-retain -n storage-lab --wait=true
kubectl delete pvc catalog-retain -n storage-lab --wait=true
kubectl get pv
# retain volume Released, reclaim Retain
kubectl delete pod catalog-writer -n storage-lab --wait=true
kubectl delete pvc catalog-data -n storage-lab --wait=true
kubectl get pv
# the Delete volume for catalog-data is gone
```

Retain keeps the volume as Released after the claim is deleted. Delete removes the volume.

### Pending claim with a missing StorageClass

```bash
kubectl apply -f pending-pvc.yaml -f pending-pod.yaml
kubectl get pvc,pod -n storage-lab
# catalog-missing-class Pending
# catalog-pending Pending
kubectl describe pvc catalog-missing-class -n storage-lab
# ProvisioningFailed: storageclass.storage.k8s.io "fast-missing" not found
kubectl describe pod catalog-pending -n storage-lab
# FailedScheduling: pod has unbound immediate PersistentVolumeClaims
kubectl get storageclass
# local-path-retain and standard only
```

Read the claim events before changing the Pod. A Pending claim can be waiting for a consumer, requesting an unsupported access mode, or naming a StorageClass that does not exist.

## Lesson 52 StatefulSets with Persistent Storage and PostgreSQL

Lesson 52 uses the fluency kind cluster and the default StorageClass `standard` (`rancher.io/local-path`). A StatefulSet gives each replica a stable name, a stable DNS name through a headless Service, and its own PersistentVolumeClaim from `volumeClaimTemplates`.

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-10/lesson-52
kubectl apply -f namespace.yaml
kubectl apply -f postgres-secret.yaml
kubectl get secret postgres-secret -n postgres-lab
# postgres-secret   Opaque   3
```

`postgres-secret.yaml` stores `POSTGRES_USER=catalog`, `POSTGRES_PASSWORD=catalog-pass` and `POSTGRES_DB=catalog`. The StatefulSet loads those keys with `envFrom`, so the password is not written into the container spec.

### Headless Service and stable Pod names

`postgres-headless.yaml` sets `clusterIP: None`. A headless Service does not allocate a virtual IP. DNS returns the address of each selected Pod.

```bash
kubectl apply -f postgres-headless.yaml
kubectl get svc postgres -n postgres-lab
# postgres   ClusterIP   None   5432/TCP
kubectl apply -f postgres-sts.yaml
kubectl rollout status sts/postgres -n postgres-lab --timeout=180s
# statefulset rolling update complete 2 pods
kubectl get sts,pod,pvc,svc -n postgres-lab -o wide
# postgres-0 and postgres-1 Running
# data-postgres-0 and data-postgres-1 Bound, 1Gi, RWO, standard
kubectl exec -n postgres-lab postgres-0 -- getent hosts postgres-0.postgres.postgres-lab.svc.cluster.local
# 10.244.0.196    postgres-0.postgres.postgres-lab.svc.cluster.local
kubectl exec -n postgres-lab postgres-0 -- getent hosts postgres-1.postgres.postgres-lab.svc.cluster.local
# 10.244.0.198    postgres-1.postgres.postgres-lab.svc.cluster.local
```

The StatefulSet name plus the ordinal is the Pod name. `serviceName: postgres` ties those ordinals to the headless Service, so `postgres-0.postgres.postgres-lab.svc.cluster.local` stays the name of ordinal zero even when the Pod is recreated with a new IP.

### Secret, readiness and volumeClaimTemplates

```bash
kubectl get sts postgres -n postgres-lab -o custom-columns=SERVICE:.spec.serviceName,STRATEGY:.spec.updateStrategy.type,CLAIM:.spec.volumeClaimTemplates[0].metadata.name
# SERVICE    STRATEGY        CLAIM
# postgres   RollingUpdate   data
```

`volumeClaimTemplates` names the claim template `data`. Kubernetes creates `data-postgres-0` for `postgres-0` and `data-postgres-1` for `postgres-1`. `PGDATA` is `/var/lib/postgresql/data/pgdata`, a subdirectory of the mounted volume, so the lost+found directory on the volume does not block initialization. The readiness probe runs `pg_isready -U catalog -d catalog`, so the Pod is Ready only after PostgreSQL accepts connections.

### Data survives Pod deletion

```bash
kubectl exec -n postgres-lab postgres-0 -- psql -U catalog -d catalog -c "CREATE TABLE orders (id serial primary key, note text); INSERT INTO orders (note) VALUES ('catalog-orders-v1'); SELECT * FROM orders;"
# catalog-orders-v1
kubectl delete pod postgres-0 -n postgres-lab --grace-period=1 --wait=true
kubectl wait -n postgres-lab --for=condition=Ready pod/postgres-0 --timeout=120s
kubectl get pvc data-postgres-0 -n postgres-lab
# data-postgres-0   Bound
kubectl exec -n postgres-lab postgres-0 -- psql -U catalog -d catalog -c "SELECT * FROM orders;"
# catalog-orders-v1
```

Deleting the Pod does not delete `data-postgres-0`. The replacement Pod is again named `postgres-0` and mounts the same claim, so the row is still there.

### Ordered scaling and retained claims

```bash
kubectl scale sts/postgres -n postgres-lab --replicas=3
kubectl rollout status sts/postgres -n postgres-lab --timeout=180s
kubectl get pod,pvc -n postgres-lab
# postgres-0, postgres-1, postgres-2 Running
# data-postgres-0, data-postgres-1, data-postgres-2 Bound
kubectl scale sts/postgres -n postgres-lab --replicas=1
kubectl get pod,pvc -n postgres-lab
# only postgres-0 Running
# data-postgres-0, data-postgres-1 and data-postgres-2 stay Bound
kubectl scale sts/postgres -n postgres-lab --replicas=2
kubectl rollout status sts/postgres -n postgres-lab --timeout=180s
kubectl get pod,pvc -n postgres-lab
# postgres-0 and postgres-1 Running
# the three claims stay Bound
```

StatefulSets create and delete Pods in ordinal order. Scaling down removes the highest ordinal first. The PersistentVolumeClaims are retained, so scaling back up reattaches `postgres-1` to `data-postgres-1`.

### Update strategy

```bash
kubectl get sts postgres -n postgres-lab -o jsonpath='{.spec.updateStrategy}' && echo
# {"type":"RollingUpdate"}
```

RollingUpdate updates StatefulSet Pods from the highest ordinal down to ordinal zero. The other built-in type is OnDelete, which waits until you delete a Pod before that Pod receives the new revision. This lesson records the strategy; it does not roll a new image.

### Wrong password and a Pending claim

A local connection inside the Pod can succeed even with a wrong password, because `pg_hba.conf` trusts local sockets and `127.0.0.1`. Connect over the stable DNS name so PostgreSQL enforces password authentication.

```bash
kubectl exec -n postgres-lab postgres-1 -- env PGPASSWORD=wrong-pass psql -h postgres-0.postgres.postgres-lab.svc.cluster.local -U catalog -d catalog -c "SELECT 1;"
# FATAL: password authentication failed for user "catalog"
kubectl exec -n postgres-lab postgres-1 -- env PGPASSWORD=catalog-pass psql -h postgres-0.postgres.postgres-lab.svc.cluster.local -U catalog -d catalog -c "SELECT current_user;"
# catalog
```

```bash
kubectl apply -f postgres-sts-bad-class.yaml
kubectl get sts,pod,pvc -n postgres-lab
# postgres-missing-0 Pending
# data-postgres-missing-0 Pending, StorageClass fast-missing
kubectl describe pvc data-postgres-missing-0 -n postgres-lab
# ProvisioningFailed: storageclass.storage.k8s.io "fast-missing" not found
kubectl describe pod postgres-missing-0 -n postgres-lab
# FailedScheduling: pod has unbound immediate PersistentVolumeClaims
```

When a StatefulSet Pod stays Pending, read the claim events first. Here the claim names StorageClass `fast-missing`, which does not exist, so the volume is never provisioned and the Pod cannot be scheduled.

```bash
kubectl delete ns postgres-lab --wait=true
```

## Lesson 53 Requests, Limits and QoS

Lesson 53 uses the fluency kind cluster. A request is what the scheduler reserves. A limit is the ceiling the runtime enforces. The requests and limits also place the Pod in a quality of service class.

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-10/lesson-53
kubectl apply -f namespace.yaml
```

### The three quality of service classes

`qos-guaranteed.yaml` sets CPU request and limit to 100m, and memory request and limit to 64Mi. `qos-burstable.yaml` sets requests below limits: CPU 50m request and 200m limit, memory 32Mi request and 128Mi limit. `qos-besteffort.yaml` sets no resources.

```bash
kubectl apply -f qos-guaranteed.yaml
kubectl apply -f qos-burstable.yaml
kubectl apply -f qos-besteffort.yaml
kubectl wait -n qos-lab --for=condition=Ready pod/qos-guaranteed pod/qos-burstable pod/qos-besteffort --timeout=60s
kubectl get pod -n qos-lab -o custom-columns=NAME:.metadata.name,QOS:.status.qosClass,CPU_REQ:.spec.containers[0].resources.requests.cpu,CPU_LIM:.spec.containers[0].resources.limits.cpu,MEM_REQ:.spec.containers[0].resources.requests.memory,MEM_LIM:.spec.containers[0].resources.limits.memory
# qos-besteffort   BestEffort
# qos-burstable    Burstable    50m   200m   32Mi   128Mi
# qos-guaranteed   Guaranteed   100m  100m   64Mi   64Mi
```

Guaranteed requires CPU and memory requests and limits, with each request equal to its limit. Burstable has at least one request or limit, but is not Guaranteed. BestEffort has neither.

### Memory limit and OOMKilled

`oom-demo.yaml` requests 32Mi and limits memory to 64Mi. The container keeps allocating memory.

```bash
kubectl apply -f oom-demo.yaml
kubectl get pod oom-demo -n qos-lab
# oom-demo   0/1   OOMKilled
kubectl describe pod oom-demo -n qos-lab
# Reason: OOMKilled
# Exit Code: 137
```

Memory is not throttled. When the container crosses the memory limit, the kernel kills it.

### CPU limit and throttling

`cpu-throttle.yaml` requests 50m CPU and limits CPU to 100m. The container runs a busy loop.

```bash
kubectl apply -f cpu-throttle.yaml
kubectl wait -n qos-lab --for=condition=Ready pod/cpu-throttle --timeout=40s
kubectl exec -n qos-lab cpu-throttle -- cat /sys/fs/cgroup/cpu.stat
# nr_periods ...
# nr_throttled 65
# throttled_usec ...
```

A CPU limit slows the container. It does not kill it. `nr_throttled` counts the periods in which the container was held back.

### Pod-level resources

`pod-level.yaml` has two containers, `api` and `worker`. The budget is on the Pod, under `spec.resources`: request 200m CPU and 128Mi memory, limit 400m CPU and 256Mi memory.

```bash
kubectl apply -f pod-level.yaml
kubectl wait -n qos-lab --for=condition=Ready pod/pod-level --timeout=60s
kubectl get pod pod-level -n qos-lab
# pod-level   2/2   Running
kubectl get pod pod-level -n qos-lab -o jsonpath='{.spec.resources}'
# limits cpu 400m memory 256Mi, requests cpu 200m memory 128Mi
kubectl get pod pod-level -n qos-lab -o jsonpath='{.status.qosClass}'
# Burstable
```

Pod-level resources let the containers share one budget.

### Pending memory request and an invalid limit

```bash
kubectl apply -f too-large.yaml
kubectl get pod too-large -n qos-lab
# too-large   0/1   Pending
kubectl describe pod too-large -n qos-lab
# FailedScheduling: 0/1 nodes are available: 1 Insufficient memory
kubectl apply -f limit-below-request.yaml
# The Pod "limit-below-request" is invalid: spec.containers[0].resources.requests: Invalid value: "128Mi": must be less than or equal to memory limit of 64Mi
```

The scheduler compares the request with allocatable memory. The fluency node has about 16Gi allocatable, so a 32Gi request stays Pending. A limit below the request is rejected before the Pod is created.

```bash
kubectl delete ns qos-lab --wait=true
```

## Lesson 54 ResourceQuotas and LimitRanges

Lesson 54 uses the fluency kind cluster and the namespace `quota-lab`. A LimitRange sets defaults, minimums, and maximums for containers in one namespace. A ResourceQuota sets a hard budget for the namespace and records how much of that budget admitted Pods have used.

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-10/lesson-54
kubectl apply -f namespace.yaml
```

### LimitRange defaults

`limitrange.yaml` creates `catalog-limits`. For containers it sets a default request of 100m CPU and 64Mi memory, a default limit of 200m CPU and 128Mi memory, a minimum of 50m CPU and 32Mi memory, and a maximum of 500m CPU and 256Mi memory. `pod-no-resources.yaml` creates `catalog-defaulted` with no resources, so the LimitRange fills them in.

```bash
kubectl apply -f limitrange.yaml
kubectl describe limitrange catalog-limits -n quota-lab
# Container   memory    32Mi  256Mi  64Mi   128Mi
# Container   cpu       50m   500m   100m   200m
kubectl apply -f pod-no-resources.yaml
kubectl wait -n quota-lab --for=condition=Ready pod/catalog-defaulted --timeout=60s
kubectl get pod catalog-defaulted -n quota-lab -o jsonpath='{.spec.containers[0].resources}'
# {"limits":{"cpu":"200m","memory":"128Mi"},"requests":{"cpu":"100m","memory":"64Mi"}}
```

The default request is what the Pod is charged against a quota when it omitted requests. The default limit is the ceiling written onto that container.

### ResourceQuota usage

`quota.yaml` creates `catalog-quota` with hard limits of 3 Pods, 500m CPU requests, 256Mi memory requests, 1 CPU of limits, and 512Mi of memory limits. `catalog-defaulted` is already counted. `pod-small.yaml` asks for the same amounts as those defaults.

```bash
kubectl apply -f quota.yaml
kubectl describe resourcequota catalog-quota -n quota-lab
# pods             1      3
# requests.cpu     100m   500m
# requests.memory  64Mi   256Mi
kubectl apply -f pod-small.yaml
kubectl describe resourcequota catalog-quota -n quota-lab
# pods             2      3
# requests.cpu     200m   500m
# requests.memory  128Mi  256Mi
kubectl get pod -n quota-lab
# catalog-defaulted   1/1   Running
# catalog-small       0/1   ContainerCreating
```

The quota adds each admitted Pod to the used column. Used is compared with hard before the next Pod is admitted.

### A Pod that exceeds the quota

`pod-over-quota.yaml` requests 400m CPU and 200Mi memory. Added to the 200m and 128Mi already used, that would pass 500m and 256Mi.

```bash
kubectl apply -f pod-over-quota.yaml
# Error from server (Forbidden): pods "catalog-over-quota" is forbidden: exceeded quota: catalog-quota, requested: requests.cpu=400m,requests.memory=200Mi, used: requests.cpu=200m,requests.memory=128Mi, limited: requests.cpu=500m,requests.memory=256Mi
kubectl get pod -n quota-lab
# catalog-defaulted
# catalog-small
```

The API rejects the Pod at admission. It is not created, so it does not appear as Pending.

### A Pod below the LimitRange minimum

`pod-below-min.yaml` requests 10m CPU and 16Mi memory, below the minimum of 50m and 32Mi.

```bash
kubectl apply -f pod-below-min.yaml
# Error from server (Forbidden): pods "catalog-below-min" is forbidden: [minimum cpu usage per Container is 50m, but request is 10m, minimum memory usage per Container is 32Mi, but request is 16Mi]
```

This rejection comes from the LimitRange, not from the quota. The message names the minimum and the request that was too small.

### The Pod count limit

`pod-third.yaml` is admitted and brings the Pod count to 3 of 3. `pod-fourth.yaml` asks for the same small resources, but the Pod count is already full.

```bash
kubectl apply -f pod-third.yaml
kubectl describe resourcequota catalog-quota -n quota-lab
# pods             3      3
# requests.cpu     300m   500m
# requests.memory  192Mi  256Mi
kubectl apply -f pod-fourth.yaml
# Error from server (Forbidden): pods "catalog-fourth" is forbidden: exceeded quota: catalog-quota, requested: pods=1, used: pods=3, limited: pods=3
kubectl get pod,resourcequota -n quota-lab
# pods: 3/3, requests.cpu: 300m/500m, requests.memory: 192Mi/256Mi
```

The Pod count is a separate hard limit. A Pod can fit the CPU and memory budget and still be rejected because the namespace already has three Pods.

```bash
kubectl delete ns quota-lab --wait=true
```

## Lesson 55 Scheduling: Node Selectors, Affinity, Taints, Tolerations and Topology Spread

Lesson 55 uses a dedicated kind cluster named `sched55`, with one control plane and two workers. The fluency cluster has one node, so it cannot show topology spread dividing Pods across hostnames. `sched55` uses `/tmp/l55-kubeconfig` and does not change fluency.

```bash
kind create cluster --name sched55 --image kindest/node:v1.37.0 --config kind-sched55.yaml --kubeconfig /tmp/l55-kubeconfig
kind load docker-image catalog-api:3.2.0 --name sched55
export KUBECONFIG=/tmp/l55-kubeconfig
cd stage-10/lesson-55
kind get clusters
kubectl get nodes -o wide
```

### Label the workers

```bash
kubectl label node sched55-worker disktype=ssd topology.kubernetes.io/zone=zone-a --overwrite
kubectl label node sched55-worker2 disktype=nvme topology.kubernetes.io/zone=zone-b --overwrite
kubectl get nodes -L disktype,topology.kubernetes.io/zone
# sched55-worker    ssd    zone-a
# sched55-worker2   nvme   zone-b
kubectl apply -f namespace.yaml
```

A node selector and node affinity match these labels. The zone label is the topology domain for zone spread.

### Node selectors

```bash
kubectl apply -f pod-selector-ssd.yaml
kubectl apply -f pod-selector-nvme.yaml
kubectl apply -f pod-selector-miss.yaml
kubectl get pod -n sched-lab -o wide
# catalog-selector-ssd    Running   sched55-worker
# catalog-selector-nvme   Running   sched55-worker2
# catalog-selector-miss   Pending   <none>
```

`nodeSelector` is an exact label match. `disktype: hdd` matches no node, so that Pod stays Pending. The event says nodes did not match the Pod's node affinity/selector.

### Required and preferred node affinity

```bash
kubectl apply -f pod-affinity-required.yaml
kubectl apply -f pod-affinity-preferred.yaml
kubectl get pod -n sched-lab -o wide
# catalog-affinity-required    Running   sched55-worker
# catalog-affinity-preferred   Running   sched55-worker2
```

`requiredDuringSchedulingIgnoredDuringExecution` is mandatory. `preferredDuringSchedulingIgnoredDuringExecution` is a preference. The preferred Pod can still run if no node matches the preference.

### Taints and tolerations

```bash
kubectl taint node sched55-worker dedicated=catalog:NoSchedule --overwrite
kubectl apply -f pod-no-toleration.yaml
# catalog-no-toleration   Pending
kubectl apply -f pod-toleration.yaml
# catalog-toleration      Running   sched55-worker
kubectl taint node sched55-worker dedicated=catalog:NoSchedule-
```

A taint repels Pods that do not tolerate it. A toleration does not attract a Pod. It only allows the Pod onto a node that would otherwise repel it. Both of these Pods select `disktype=ssd`, so the only matching node is the tainted worker.

### Topology spread

```bash
kubectl apply -f deploy-spread-host.yaml
kubectl get pod -n sched-lab -l app=spread-host -o wide
# two Pods on sched55-worker and two on sched55-worker2
kubectl apply -f deploy-spread-zone.yaml
kubectl get pod -n sched-lab -l app=spread-zone -o wide
# two Pods on sched55-worker in zone-a and two on sched55-worker2 in zone-b
```

`maxSkew: 1` keeps the replica counts close across the topology key. `nodeTaintsPolicy: Honor` excludes the tainted control plane from the skew calculation, because these Pods do not tolerate that taint.

```bash
kubectl delete ns sched-lab --wait=true
```


## Lesson 56 Workload Scaling: Horizontal Pod Autoscaler and Pod Disruption Budgets

Lesson 56 uses the fluency kind cluster and `/tmp/l31-kubeconfig`. The Horizontal Pod Autoscaler needs CPU metrics from metrics-server. Utilization is a percentage of the container CPU request, not of the node.

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-10/lesson-56
kubectl apply -f metrics-server-components.yaml
kubectl get deployment metrics-server -n kube-system
# metrics-server   1/1
kubectl top nodes
kubectl apply -f namespace.yaml
```

### Read the Deployment and the autoscaler

```bash
kubectl apply -f deploy-hpa.yaml
kubectl rollout status deployment/catalog-scale -n scale-lab --timeout=90s
kubectl apply -f hpa.yaml
kubectl get hpa catalog-scale -n scale-lab
# catalog-scale   Deployment/catalog-scale   cpu: 0%/50%   1   4   1
kubectl get deployment catalog-scale -n scale-lab
# catalog-scale   1/1
kubectl top pod -n scale-lab
kubectl describe hpa catalog-scale -n scale-lab
```

`hpa.yaml` targets Deployment `catalog-scale`, with `minReplicas: 1`, `maxReplicas: 4`, and `averageUtilization: 50`. `scaleDown.stabilizationWindowSeconds: 30` delays a scale-down so a brief dip does not remove replicas immediately. While the Deployment is idle, the calculated size is below the minimum, so describe reports `ScalingLimited` with reason `TooFewReplicas`.

### CPU load scales the Deployment up

```bash
kubectl patch deployment catalog-scale -n scale-lab --type=json -p '[{"op":"replace","path":"/spec/template/spec/containers/0/command","value":["sh","-c","while true; do :; done"]}]'
kubectl rollout status deployment/catalog-scale -n scale-lab --timeout=120s
kubectl get hpa catalog-scale -n scale-lab
# cpu: 501%/50%   replicas 4
kubectl get deployment catalog-scale -n scale-lab
# catalog-scale   4/4
kubectl get pods -n scale-lab -l app=catalog-scale -o wide
kubectl top pod -n scale-lab -l app=catalog-scale
# about 501m
kubectl describe hpa catalog-scale -n scale-lab
# SuccessfulRescale  New size: 4; reason: cpu resource utilization (percentage of request) above target
```

The busy loop drives CPU toward the 500m limit. The request is 100m, so 501m is about 501 percent of the request. 501 divided by the 50 percent target is about 10, but `maxReplicas: 4` caps the Deployment at 4. Describe then reports `ScalingLimited` with reason `TooManyReplicas`.

### Removing load scales the Deployment down

```bash
kubectl patch deployment catalog-scale -n scale-lab --type=json -p '[{"op":"replace","path":"/spec/template/spec/containers/0/command","value":["sleep","3600"]}]'
kubectl rollout status deployment/catalog-scale -n scale-lab --timeout=120s
kubectl get hpa catalog-scale -n scale-lab
# cpu: 0%/50%
kubectl get deployment catalog-scale -n scale-lab
# catalog-scale   1/1
kubectl top pod -n scale-lab -l app=catalog-scale
```

The sleep command removes the CPU load. The HPA waits for the 30 second scale-down stabilization window, then returns `catalog-scale` to 1 replica.

### A disruption budget allows one eviction

```bash
kubectl apply -f deploy-pdb.yaml
kubectl rollout status deployment/catalog-pdb -n scale-lab --timeout=90s
kubectl apply -f pdb.yaml
kubectl get pdb catalog-pdb -n scale-lab
# minAvailable 2, allowed disruptions 1
kubectl get pods -n scale-lab -l app=catalog-pdb -o wide
sed "s/REPLACE/<pod-name>/" eviction.json > eviction-allowed.json
kubectl create --raw /api/v1/namespaces/scale-lab/pods/<pod-name>/eviction -f eviction-allowed.json
# {"kind":"Status","apiVersion":"v1","metadata":{},"status":"Success","code":201}
```

`deploy-pdb.yaml` runs 3 replicas. `minAvailable: 2` means one Pod can be voluntarily disrupted and two remain available. The eviction subresource is what `kubectl drain` uses, so this is the same check a drain performs.

### The budget blocks the next eviction

```bash
kubectl scale deployment/catalog-pdb -n scale-lab --replicas=2
kubectl rollout status deployment/catalog-pdb -n scale-lab --timeout=90s
kubectl get pdb catalog-pdb -n scale-lab
# allowed disruptions 0
sed "s/REPLACE/<pod-name>/" eviction.json > eviction-blocked.json
kubectl create --raw /api/v1/namespaces/scale-lab/pods/<pod-name>/eviction -f eviction-blocked.json
# Error from server (TooManyRequests): Cannot evict pod as it would violate the pod's disruption budget.
kubectl describe pdb catalog-pdb -n scale-lab
```

With 2 available Pods and `minAvailable: 2`, allowed disruptions is 0. The eviction is rejected. A Pod Disruption Budget limits voluntary disruptions such as drains and the eviction API. It does not stop a node crash or another involuntary failure.

```bash
kubectl delete ns scale-lab --wait=true
```

## Lesson 57 Node Autoscaling: Cluster Autoscaler Concepts and a Local Scale-Out Walkthrough

Lesson 57 uses a dedicated kind cluster named `nodes57` and `/tmp/l57-kubeconfig`. Cluster Autoscaler needs a cloud provider, so the lab adds and removes a kind worker by hand and watches Pending Pods schedule. `create_lab.sh` creates one control plane and two workers, loads `catalog-api:3.2.0`, stops `nodes57-worker2`, and deletes its Node object.

```bash
export KUBECONFIG=/tmp/l57-kubeconfig
cd stage-10/lesson-57
bash create_lab.sh
kind get clusters
kubectl get nodes
# nodes57-control-plane Ready control-plane
# nodes57-worker Ready
kubectl apply -f namespace.yaml
```

`kind get clusters` lists the clusters on the machine. After setup, `kubectl get nodes` shows only the control plane and the first worker. The control plane taint keeps ordinary application Pods off that node.

### Read the workload and start one replica

```bash
nl -ba deploy-spread.yaml
kubectl apply -f deploy-spread.yaml
kubectl rollout status deployment/catalog-nodes -n nodes-lab --timeout=90s
kubectl get pods -n nodes-lab -o wide
# catalog-nodes ... 1/1 Running ... nodes57-worker
```

`deploy-spread.yaml` is a Deployment named `catalog-nodes` with `replicas: 1`. The selector and the Pod template both use `app: catalog-nodes`. Under `affinity.podAntiAffinity`, `requiredDuringSchedulingIgnoredDuringExecution` with `topologyKey: kubernetes.io/hostname` prevents two Pods with that label from sharing a node. The container runs `sleep 3600`, requests `100m` CPU and `32Mi` memory. Cluster Autoscaler uses requests, because requests are the capacity reserved for the Pod.

### A second replica stays Pending

```bash
kubectl scale deployment/catalog-nodes -n nodes-lab --replicas=2
kubectl get pods -n nodes-lab -o wide
# one Running on nodes57-worker, one Pending
kubectl describe pod <pending-pod> -n nodes-lab
# PodScheduled False
# FailedScheduling: 1 node(s) didn't match pod anti-affinity rules, 1 node(s) had untolerated taint(s)
```

The Deployment creates a second Pod, but no eligible node remains. Cluster Autoscaler watches unschedulable Pods, simulates adding a node to each node group, and asks the cloud provider to add a machine when that would let the Pod run. It also respects each node group's minimum and maximum size.

### Bring a worker online for the Pending Pod

```bash
docker start nodes57-worker2
kubectl wait --for=condition=Ready node/nodes57-worker2 --timeout=90s
kubectl get nodes
# control plane and both workers Ready
kubectl get pods -n nodes-lab -o wide
# one catalog-nodes Pod on nodes57-worker, one on nodes57-worker2
```

Starting the stopped worker stands in for a cloud provider creating a virtual machine. The kubelet registers the node again. The scheduler reconsiders the Pending Pod because the available capacity changed. The first Pod stays on the first worker, because Kubernetes does not move a Running Pod just because a new node appeared.

### A disruption budget blocks the drain

```bash
nl -ba pdb.yaml
kubectl apply -f pdb.yaml
kubectl get pdb catalog-nodes -n nodes-lab
# maxUnavailable 0, allowed disruptions 0
kubectl drain nodes57-worker2 --ignore-daemonsets --timeout=10s
# Cannot evict pod as it would violate the pod's disruption budget.
kubectl get nodes
# nodes57-worker2 Ready,SchedulingDisabled
kubectl delete pdb catalog-nodes -n nodes-lab
```

`pdb.yaml` selects `catalog-nodes` and sets `maxUnavailable: 0`, so no voluntary eviction of those Pods is allowed. Drain cordons the node first, then requests evictions. The budget rejects the eviction, and the drain stops when its timeout expires. A budget that is too strict can prevent scale-down. Deleting the PDB removes that restriction. The second worker stays cordoned.

### Drain and remove the unneeded worker

```bash
kubectl scale deployment/catalog-nodes -n nodes-lab --replicas=1
kubectl rollout status deployment/catalog-nodes -n nodes-lab --timeout=90s
kubectl get pods -n nodes-lab -o wide
# the remaining replica is on nodes57-worker
kubectl drain nodes57-worker2 --ignore-daemonsets --delete-emptydir-data --timeout=90s
# node/nodes57-worker2 already cordoned
# node/nodes57-worker2 drained
docker stop nodes57-worker2
kubectl delete node nodes57-worker2
kubectl get nodes
# control plane and nodes57-worker only
kubectl apply -f pod-impossible.yaml
kubectl get pods -n nodes-lab -o wide
# catalog-gpu Pending
kubectl describe pod catalog-gpu -n nodes-lab
```

Scaling back to 1 replica removes the Pod from the second worker. The drain then succeeds. Stopping the container stands in for terminating the machine, and deleting the Node object removes that capacity from the scheduler. Cluster Autoscaler uses the same order: cordon, evict, remove the machine, delete the node. `pod-impossible.yaml` requires `accelerator: nvidia`. The remaining worker does not have that label, and the control plane has its taint, so the Pod stays Pending. Adding another ordinary worker would not help.

## Lesson 58 Rollbacks and Rollout Failures: Rollout History, Undo and Stuck Deployments

Lesson 58 uses the fluency kind cluster and `/tmp/l31-kubeconfig`. Namespace `rollback-lab`. The Deployment `catalog-rollout` starts on `catalog-api:3.1.0`.

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-10/lesson-58
kubectl apply -f namespace.yaml
nl -ba deploy-rollout.yaml
kubectl apply -f deploy-rollout.yaml
kubectl rollout status deployment/catalog-rollout -n rollback-lab --timeout=90s
kubectl get deploy,rs,pods -n rollback-lab -o wide
kubectl rollout history deployment/catalog-rollout -n rollback-lab
# 1  Initial release catalog-api 3.1.0
```

`kubernetes.io/change-cause` records why a revision exists. `revisionHistoryLimit: 5` keeps old ReplicaSets for history and rollback. `progressDeadlineSeconds: 30` is shorter than the default of 600 seconds, so a stalled rollout is visible quickly.

### Update the image and read the history

```bash
kubectl patch deployment catalog-rollout -n rollback-lab --type merge -p '{"metadata":{"annotations":{"kubernetes.io/change-cause":"Update catalog-api to 3.2.0"}},"spec":{"template":{"spec":{"containers":[{"name":"catalog-api","image":"catalog-api:3.2.0"}]}}}}'
kubectl rollout status deployment/catalog-rollout -n rollback-lab --timeout=90s
kubectl rollout history deployment/catalog-rollout -n rollback-lab
# 1  Initial release catalog-api 3.1.0
# 2  Update catalog-api to 3.2.0
kubectl rollout history deployment/catalog-rollout -n rollback-lab --revision=1
# Image: catalog-api:3.1.0
kubectl rollout history deployment/catalog-rollout -n rollback-lab --revision=2
# Image: catalog-api:3.2.0
kubectl get rs -n rollback-lab
```

The patch changes the change cause and the Pod template together. A Pod template change creates a new revision. The previous ReplicaSet stays at zero replicas so it can be restored.

### A missing image leaves the rollout stuck

```bash
kubectl patch deployment catalog-rollout -n rollback-lab --type merge -p '{"metadata":{"annotations":{"kubernetes.io/change-cause":"Broken image catalog-api 9.9.9"}},"spec":{"template":{"spec":{"containers":[{"name":"catalog-api","image":"catalog-api:9.9.9"}]}}}}'
kubectl get deploy,rs,pods -n rollback-lab
# old Pods Running, new Pod ErrImagePull
kubectl rollout status deployment/catalog-rollout -n rollback-lab --timeout=45s
# error: deployment "catalog-rollout" exceeded its progress deadline
kubectl describe deployment catalog-rollout -n rollback-lab
# Available True MinimumReplicasAvailable
# Progressing False ProgressDeadlineExceeded
```

A rolling update does not remove a healthy old Pod until the new Pod is ready. The Deployment can stay available while the rollout is stuck. Describe the new Pod and read its events: the pull of `catalog-api:9.9.9` fails with `ErrImagePull`, then `ImagePullBackOff`.

### Undo

```bash
kubectl rollout undo deployment/catalog-rollout -n rollback-lab
kubectl rollout status deployment/catalog-rollout -n rollback-lab --timeout=90s
kubectl rollout history deployment/catalog-rollout -n rollback-lab
# 1, 3, and 4; revision 4 is the restored catalog-api 3.2.0 release
kubectl get deploy,rs,pods -n rollback-lab -o wide
# image catalog-api:3.2.0
kubectl rollout undo deployment/catalog-rollout -n rollback-lab --to-revision=1
kubectl rollout status deployment/catalog-rollout -n rollback-lab --timeout=90s
kubectl rollout history deployment/catalog-rollout -n rollback-lab
# 5  Initial release catalog-api 3.1.0
kubectl get deployment catalog-rollout -n rollback-lab -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
# catalog-api:3.1.0
```

Undo copies an earlier Pod template back onto the Deployment and records it as a new revision. It does not delete the failed revision while `revisionHistoryLimit` still keeps it. A rollback is itself a rollout.


## Lesson 59 Troubleshooting Drill: PVC Pending, Quota Rejections and Unschedulable Pods

Lesson 59 uses the fluency kind cluster and /tmp/l31-kubeconfig. Namespace drill-lab. The image is catalog-api:3.2.0. This lesson closes Stage 10.

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-10/lesson-59
kubectl apply -f namespace.yaml
kubectl get storageclass
# standard (default) rancher.io/local-path Delete WaitForFirstConsumer
# local-path-retain rancher.io/local-path Retain WaitForFirstConsumer
nl -ba pending-pvc.yaml
# storageClassName: fast-missing
kubectl apply -f pending-pvc.yaml
kubectl apply -f pvc-pod.yaml
kubectl get pvc,pods -n drill-lab
# catalog-data Pending, catalog-data-user Pending
kubectl describe pvc catalog-data -n drill-lab
# Warning ProvisioningFailed storageclass.storage.k8s.io "fast-missing" not found
kubectl describe pod catalog-data-user -n drill-lab
# Warning FailedScheduling pod has unbound immediate PersistentVolumeClaims
```

standard uses WaitForFirstConsumer, so it waits for a Pod before creating the volume. That is not why this claim is Pending. The consumer Pod already exists. The claim names a StorageClass that does not exist. The scheduler then refuses to place the Pod because its claim is not bound. The word immediate in that message is the scheduler wording for an unbound claim.

### Replace the claim with a StorageClass that exists

```bash
kubectl delete pod catalog-data-user -n drill-lab --wait=true
kubectl delete pvc catalog-data -n drill-lab --wait=true
nl -ba fixed-pvc.yaml
# storageClassName: standard
kubectl apply -f fixed-pvc.yaml
kubectl apply -f pvc-pod.yaml
kubectl wait --for=condition=Ready pod/catalog-data-user -n drill-lab --timeout=25s
kubectl get pvc,pods -n drill-lab
# catalog-data Bound 1Gi RWO standard
# catalog-data-user 1/1 Running
```

storageClassName cannot be changed on an existing claim, so the fix deletes the claim and creates it again. Delete the consumer Pod first so the claim is not held by a mounted volume. The corrected claim names standard. The consumer Pod lets that WaitForFirstConsumer class provision and bind the volume.

### Read a ResourceQuota rejection

```bash
nl -ba quota.yaml
# pods: "4"
# requests.cpu: 200m
# requests.memory: 128Mi
kubectl apply -f quota.yaml
kubectl describe quota drill-quota -n drill-lab
# pods 1 of 4, requests.cpu 0 of 200m
nl -ba pod-over-quota.yaml
# requests cpu 400m, memory 64Mi
kubectl apply -f pod-over-quota.yaml
# Error from server (Forbidden): exceeded quota: drill-quota, requested: requests.cpu=400m, used: requests.cpu=0, limited: requests.cpu=200m
```

catalog-data-user is counted as one Pod, and its CPU request is zero because that Pod does not set requests. catalog-over-quota asks for 400m CPU, which is above the 200m limit. The API server returns Forbidden. The Pod is never created, so kubectl get pods will not show it as Pending. A rejection happens at admission. A Pending Pod was accepted and then could not be placed.

### Create a Pod that fits the quota

```bash
nl -ba pod-fits-quota.yaml
# requests cpu 100m, memory 64Mi
kubectl apply -f pod-fits-quota.yaml
kubectl get pods -n drill-lab
# catalog-fits-quota alongside catalog-data-user
kubectl describe quota drill-quota -n drill-lab
# pods 2 of 4, requests.cpu 100m of 200m, requests.memory 64Mi of 128Mi
```

The quota did not change. The request did. When a create is forbidden by quota, compare the requested amount with used and hard before changing the workload. If the request is larger than the remaining quota, either lower the request or raise the quota.

### Diagnose an unschedulable Pod

```bash
nl -ba pod-unschedulable.yaml
# nodeSelector disktype: hdd
kubectl apply -f pod-unschedulable.yaml
kubectl get pod catalog-unschedulable -n drill-lab -o wide
# Pending, NODE <none>
kubectl describe pod catalog-unschedulable -n drill-lab
# FailedScheduling: 1 node(s) didn't match Pod's node affinity/selector
kubectl get nodes --show-labels
# fluency-control-plane has no disktype label
```

The Pod was created, so this is not a quota rejection. The selector asks for disktype=hdd, and no node has that label, so the Pod stays Pending. CPU is not the cause. The request is only 50m.

### Remove the selector and confirm the drill

```bash
kubectl delete pod catalog-unschedulable -n drill-lab --wait=true
kubectl apply -f pod-schedulable.yaml
kubectl get pods -n drill-lab -o wide
# catalog-data-user Running
# catalog-fits-quota Running
# catalog-schedulable Running on fluency-control-plane
```

catalog-schedulable has the same image and requests but no nodeSelector. The claim is bound, the quota accepted the smaller request, and the Pod without the unmatched selector was scheduled. Confirm each fix on the object that failed, not only by applying a change.

The Stage 10 challenge is in stage-10/lesson-59/challenge/README.md. The solution is in stage-10/lesson-59/solution/README.md.

## Lesson 60 Blue/Green and Canary Deployments with Services, Labels and Gateway Traffic

Lesson 60 uses the fluency kind cluster and /tmp/l31-kubeconfig. Namespace release-lab. Blue runs catalog-api:3.1.0 with the label version=blue. Green runs catalog-api:3.2.0 with the label version=green. Both Deployments also carry app=catalog. This lesson opens Stage 11.

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-11/lesson-60
kubectl apply -f namespace.yaml
kubectl apply -f blue.yaml
kubectl apply -f green.yaml
kubectl apply -f client.yaml
kubectl rollout status deployment/catalog-blue -n release-lab --timeout=90s
kubectl rollout status deployment/catalog-green -n release-lab --timeout=90s
kubectl get deploy,pods -n release-lab --show-labels
# catalog-blue version=blue, catalog-api:3.1.0
# catalog-green version=green, catalog-api:3.2.0
```

Blue and green run at the same time. The version label is what later Services and routes use to choose one Deployment or both. The client Pod is only a place to send requests from inside the cluster.

### Point the live Service at blue

```bash
nl -ba live-blue.yaml
# selector app: catalog, version: blue
kubectl apply -f live-blue.yaml
kubectl get service catalog-live -n release-lab --show-labels
kubectl get endpointslice -n release-lab -l kubernetes.io/service-name=catalog-live
kubectl exec -n release-lab release-client -- wget -qO- http://catalog-live; echo
# {"service": "catalog-api", "version": "3.1.0", "host": "catalog-blue-...", "items": 3}
```

catalog-live is the stable name clients call. Its selector includes version=blue, so the EndpointSlice lists only blue Pods. The response version 3.1.0 confirms that blue is live. Green can be running and still receive no live traffic.

### Switch the live Service to green and roll back

```bash
nl -ba live-green.yaml
# selector app: catalog, version: green
kubectl apply -f live-green.yaml && sleep 2
kubectl get service catalog-live -n release-lab --show-labels
kubectl get endpointslice -n release-lab -l kubernetes.io/service-name=catalog-live
kubectl exec -n release-lab release-client -- wget -qO- http://catalog-live; echo
# {"service": "catalog-api", "version": "3.2.0", "host": "catalog-green-...", "items": 3}
kubectl apply -f live-blue.yaml && sleep 2
kubectl exec -n release-lab release-client -- wget -qO- http://catalog-live; echo
# {"service": "catalog-api", "version": "3.1.0", "host": "catalog-blue-...", "items": 3}
```

The Service name does not change. Only the selector changes, from version=blue to version=green. Endpoints can lag the selector by a moment, so wait briefly before judging the response. After the switch, the response is version 3.2.0 from catalog-green. Applying live-blue.yaml again points catalog-live back at blue, and the response returns to version 3.1.0. That is the blue/green rollback: the previous selector is one apply away.

### Share traffic with a canary Service

```bash
nl -ba shared-service.yaml
# selector app: catalog
kubectl apply -f shared-service.yaml
kubectl scale deployment/catalog-blue -n release-lab --replicas=4
kubectl scale deployment/catalog-green -n release-lab --replicas=1
kubectl get deploy -n release-lab
# catalog-blue 4/4, catalog-green 1/1
kubectl get endpointslice -n release-lab -l kubernetes.io/service-name=catalog-shared
# five addresses
for i in $(seq 1 16); do kubectl exec -n release-lab release-client -- wget -qO- http://catalog-shared; echo; done
# responses include version 3.1.0 and version 3.2.0
```

catalog-shared selects app=catalog and does not select a version, so both blue and green Pods are endpoints. Four blue Pods and one green Pod make five ready endpoints. The share follows those ready Pods, so about one fifth of requests can reach green. Each request is chosen from the endpoints, so a short sample can differ from that ratio. A canary does not switch every request at once. Both versions stay in the path.

### Send Gateway traffic to blue

```bash
kubectl apply -f blue-service.yaml
kubectl apply -f green-service.yaml
kubectl apply -f gateway.yaml
kubectl get gateway -n release-lab
kubectl apply -f route-blue.yaml
nl -ba route-blue.yaml
# backendRefs catalog-blue weight 100
# catalog-blue weight=100
# Gateway response: {"service": "catalog-api", "version": "3.1.0", "host": "catalog-blue-...", "items": 3}
```

catalog-blue and catalog-green are separate Services, each selecting one version. release-gateway uses GatewayClass eg and one HTTP listener on port 80. The route catalog-release attaches to that Gateway and sends weight 100 to catalog-blue. The Gateway response is version 3.1.0 from catalog-blue, even though green Pods are running. Wait until the Gateway proxy Pod exists and is Ready before sending the first request.

### Shift Gateway weights to green

```bash
nl -ba route-canary.yaml
# catalog-blue weight 80, catalog-green weight 20
kubectl apply -f route-canary.yaml && sleep 3
# catalog-blue weight=80
# catalog-green weight=20
# twenty Gateway requests: most version 3.1.0, a smaller share version 3.2.0
nl -ba route-green.yaml
# catalog-green weight 100
kubectl apply -f route-green.yaml && sleep 3
# the next requests all return version 3.2.0 from catalog-green
```

The Gateway weight, not the replica count, decides this split. Weight 80 and weight 20 keep both versions in the path, which is a canary. A sample of twenty requests shows both versions, and the exact counts can differ from the weights. When the new version is healthy, weight 100 on catalog-green completes the release, and the next requests all return version 3.2.0.

A blue/green release changes who is live by changing one Service selector. A canary keeps both versions available and moves only a share of the traffic. Read the version in the response before you call either release complete.

## Lesson 61 Kustomize: Bases, Overlays and Patches for Dev, Staging and Production

Lesson 61 uses the fluency kind cluster and /tmp/l31-kubeconfig. Namespace kustomize-lab. One base defines Deployment catalog and Service catalog. Three overlays reuse that base and change the name, labels, replica count, image tag, and APP_ENV.

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-11/lesson-61
ls -la
ls -la base
nl -ba base/kustomization.yaml
# resources: deployment.yaml, service.yaml
nl -ba base/deployment.yaml
# replicas: 1, image catalog-api:3.1.0, APP_ENV base
nl -ba base/service.yaml
# selector app: catalog, port 80, targetPort 8080
kubectl kustomize base
# name catalog, replicas 1, image catalog-api:3.1.0, APP_ENV base
```

The base is the shared starting point. `kubectl kustomize` renders it without applying anything, so you can read the objects before a cluster change. The Deployment is named `catalog`, it asks for 1 replica, and the container image is `catalog-api:3.1.0`.

### Build the dev overlay

```bash
nl -ba overlays/dev/kustomization.yaml
# namespace kustomize-lab, namePrefix dev-, resources ../../base
# labels env=dev, includeSelectors true, replicas catalog count 1
nl -ba overlays/dev/env-patch.yaml
# APP_VERSION 3.1.0, APP_ENV dev
kubectl kustomize overlays/dev
# dev-catalog, namespace kustomize-lab, replicas 1, image catalog-api:3.1.0, APP_ENV dev
```

An overlay points at the base and then changes only what that environment needs. `namePrefix: dev-` renames `catalog` to `dev-catalog`. `includeSelectors: true` adds `env=dev` to the Service selector and the Pod template selector, not only to metadata. Without that, every environment Service would still select `app=catalog` and could reach the other environments. The patch changes `APP_ENV` from `base` to `dev` and keeps version 3.1.0.

### Patch the staging overlay

```bash
nl -ba overlays/staging/kustomization.yaml
# namePrefix staging-, replicas catalog count 2
# images: catalog-api newTag 3.2.0
nl -ba overlays/staging/env-patch.yaml
# APP_VERSION 3.2.0, APP_ENV staging
kubectl kustomize overlays/staging
# staging-catalog, replicas 2, image catalog-api:3.2.0, APP_ENV staging
```

Staging keeps the same base and changes three things: the prefix becomes `staging-`, the replica count becomes 2, and the image tag becomes 3.2.0. The patch sets `APP_VERSION` to 3.2.0 and `APP_ENV` to staging, so the process reports the same version the image tag names. Render the overlay before you apply it, and compare the replica count and image with the file you intended.

### Patch the production overlay

```bash
nl -ba overlays/production/kustomization.yaml
# namePrefix prod-, replicas catalog count 3
# images: catalog-api newTag 3.2.0
nl -ba overlays/production/env-patch.yaml
# APP_VERSION 3.2.0, APP_ENV production
kubectl kustomize overlays/production
# prod-catalog, replicas 3, image catalog-api:3.2.0, APP_ENV production
```

Production uses prefix `prod-` and 3 replicas. It uses the same image tag as staging, 3.2.0, and the patch sets `APP_ENV` to production. The base files stay unchanged. Each overlay is a small difference on top of one shared definition.

### Apply the three overlays

```bash
kubectl apply -f namespace.yaml
kubectl apply -k overlays/dev
kubectl apply -k overlays/staging
kubectl apply -k overlays/production
kubectl rollout status deployment/dev-catalog -n kustomize-lab --timeout=90s
kubectl rollout status deployment/staging-catalog -n kustomize-lab --timeout=90s
kubectl rollout status deployment/prod-catalog -n kustomize-lab --timeout=90s
kubectl apply -f client.yaml
kubectl get deploy,svc,pods -n kustomize-lab --show-labels
# dev-catalog 1/1, staging-catalog 2/2, prod-catalog 3/3
```

`kubectl apply -k` builds the overlay and applies the result. The prefixes keep the three Deployments and Services apart inside one namespace. Wait for each rollout before you read the replica counts. The live counts match the overlays: 1 for dev, 2 for staging, and 3 for production. The labels show `env=dev`, `env=staging`, and `env=production`.

### Check each environment

```bash
kubectl get endpointslice -n kustomize-lab
# dev-catalog: one address
# staging-catalog: two addresses
# prod-catalog: three addresses
kubectl exec -n kustomize-lab kustomize-client -- wget -qO- http://dev-catalog; echo
# {"service": "catalog-api", "version": "3.1.0", "host": "dev-catalog-...", "items": 3}
kubectl exec -n kustomize-lab kustomize-client -- wget -qO- http://staging-catalog; echo
# {"service": "catalog-api", "version": "3.2.0", "host": "staging-catalog-...", "items": 3}
kubectl exec -n kustomize-lab kustomize-client -- wget -qO- http://prod-catalog; echo
# {"service": "catalog-api", "version": "3.2.0", "host": "prod-catalog-...", "items": 3}
```

The EndpointSlice counts match the replica settings because each Service selector includes its own `env` label. The dev response is version 3.1.0 and the host name starts with `dev-catalog`. Staging and production both return version 3.2.0, and each host name starts with that environment's prefix. Read the rendered overlay, then the live replica count and the response, before you call an environment ready.

## Lesson 62 Helm 4: Install Charts, Values and Templates, Upgrade and Roll Back Releases

Lesson 62 uses the fluency kind cluster, /tmp/l31-kubeconfig, and Helm v4.3.3. Namespace helm-lab. The local chart is catalog. Release catalog is installed, upgraded with values-upgrade.yaml, and rolled back to revision 1.

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-11/lesson-62
helm version
# version.BuildInfo{Version:"v4.3.3", ...}
ls -la
ls -la catalog
ls -la catalog/templates
nl -ba catalog/Chart.yaml
# apiVersion v2, version 0.1.0, appVersion 3.1.0
nl -ba catalog/values.yaml
# replicaCount 1, image tag 3.1.0, appEnv helm
```

Helm 4.3.3 is the client used here. Chart.yaml describes the chart. The chart version 0.1.0 is the version of the chart package. appVersion 3.1.0 describes the application. values.yaml holds the defaults used by the first install.

### Read the templates

```bash
nl -ba catalog/templates/deployment.yaml
# name {{ .Release.Name }}, replicas {{ .Values.replicaCount }}
# image {{ .Values.image.repository }}:{{ .Values.image.tag }}
nl -ba catalog/templates/service.yaml
# name {{ .Release.Name }}, port from values
```

A template is a Kubernetes object with placeholders. The release name becomes the Deployment name and the Service name. replicaCount becomes the replica count. The image joins the repository and the tag. The quote function keeps APP_VERSION and APP_ENV as strings.

### Lint and render before installing

```bash
helm lint ./catalog
# 1 chart(s) linted, 0 chart(s) failed
helm template catalog ./catalog -n helm-lab
# replicas: 1, image catalog-api:3.1.0, APP_VERSION 3.1.0, APP_ENV helm
```

helm lint checks the chart. An icon recommendation is not a failure. helm template renders the objects locally and does not create a release. Read the replica count and the image in that render before you install.

### Install the catalog release

```bash
kubectl apply -f namespace.yaml
helm install catalog ./catalog -n helm-lab
# STATUS: deployed, REVISION: 1, Install complete
kubectl rollout status deployment/catalog -n helm-lab --timeout=90s
helm list -n helm-lab
# revision 1, chart catalog-0.1.0, app version 3.1.0
helm status catalog -n helm-lab
helm get values catalog -n helm-lab
# USER-SUPPLIED VALUES: null
kubectl apply -f client.yaml
kubectl get deploy,svc,pods -n helm-lab
# catalog 1/1
kubectl exec -n helm-lab helm-client -- wget -qO- http://catalog; echo
# {"service": "catalog-api", "version": "3.1.0", "host": "catalog-...", "items": 3}
```

The install creates revision 1. User-supplied values are null because the install used the chart defaults. The Deployment is 1/1, and the response is version 3.1.0.

### Upgrade with a values file

```bash
nl -ba values-upgrade.yaml
# replicaCount 2, image tag 3.2.0, appEnv upgraded
helm upgrade catalog ./catalog -n helm-lab -f values-upgrade.yaml
# REVISION: 2, Upgrade complete
kubectl rollout status deployment/catalog -n helm-lab --timeout=90s
helm history catalog -n helm-lab
# 1 superseded Install complete
# 2 deployed Upgrade complete
helm get values catalog -n helm-lab
# replicaCount 2, tag 3.2.0, appEnv upgraded
kubectl get deploy,pods -n helm-lab
# catalog 2/2
sleep 3
kubectl exec -n helm-lab helm-client -- wget -qO- http://catalog; echo
# {"service": "catalog-api", "version": "3.2.0", "host": "catalog-...", "items": 3}
```

The upgrade creates revision 2. History keeps revision 1 as superseded. The history app version column stays 3.1.0 because Chart.yaml appVersion did not change. The running image tag comes from values. Wait for the endpoints to settle before reading the response. After that wait, the response is version 3.2.0 and the Deployment is 2/2.

### Roll back to revision 1

```bash
helm rollback catalog 1 -n helm-lab
# Rollback was a success!
kubectl rollout status deployment/catalog -n helm-lab --timeout=90s
helm history catalog -n helm-lab
# 1 superseded Install complete
# 2 superseded Upgrade complete
# 3 deployed Rollback to 1
helm get values catalog -n helm-lab
# USER-SUPPLIED VALUES: null
kubectl get deploy,pods -n helm-lab
# catalog 1/1
sleep 3
kubectl exec -n helm-lab helm-client -- wget -qO- http://catalog; echo
# {"service": "catalog-api", "version": "3.1.0", "host": "catalog-...", "items": 3}
```

A rollback does not delete revision 2 and does not reuse revision 1. It writes revision 3, whose description is Rollback to 1. The replica count returns to 1, and the response returns to version 3.1.0. Check helm history, helm get values, and the live response before you call the rollback complete.

## Lesson 63 Build Your Own Helm Chart for the Catalog App, Line by Line

Lesson 63 uses the fluency kind cluster, /tmp/l31-kubeconfig, and Helm v4.3.3. Namespace chart-lab. The chart is created with helm create and then edited line by line. The prepared step files are in stage-11/lesson-63/steps.

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-11/lesson-63
ls -la
helm version
# version.BuildInfo{Version:"v4.3.3", ...}
helm create catalog
# Creating catalog
ls -la catalog
ls -la catalog/templates
nl -ba catalog/Chart.yaml
# version 0.1.0, appVersion "1.16.0"
nl -ba catalog/values.yaml | sed -n '1,20p'
# replicaCount 1, repository nginx, tag ""
```

helm create writes a scaffold, not the catalog application. appVersion 1.16.0 and the nginx repository are placeholders. The chart version 0.1.0 describes the chart package. appVersion describes the application.

### Set appVersion and the image values

```bash
cp steps/01-chart/Chart.yaml catalog/Chart.yaml
nl -ba catalog/Chart.yaml | sed -n '20,26p'
# appVersion: "3.1.0"
cp steps/02-values/values.yaml catalog/values.yaml
nl -ba catalog/values.yaml | sed -n '7,16p'
# repository: catalog-api, tag: "3.1.0"
nl -ba catalog/values.yaml | sed -n '54,60p'
# type: ClusterIP, port: 80, targetPort: 8080
```

The chart version stays 0.1.0 because that number describes the chart. appVersion 3.1.0 describes the catalog application. The empty tag is gone, so a render no longer falls back to the scaffold appVersion. targetPort 8080 is added because catalog-api listens on 8080, while clients call the Service on port 80.

### Point the container and the Service at port 8080

```bash
nl -ba catalog/templates/deployment.yaml | sed -n '36,50p'
# containerPort: {{ .Values.service.port }}
cp steps/03-ports/deployment.yaml catalog/templates/deployment.yaml
cp steps/03-ports/service.yaml catalog/templates/service.yaml
nl -ba catalog/templates/deployment.yaml | sed -n '40,48p'
# containerPort: {{ .Values.service.targetPort }}
nl -ba catalog/templates/service.yaml
# targetPort: {{ .Values.service.targetPort }}
helm lint ./catalog
# 1 chart(s) linted, 0 chart(s) failed
helm template catalog ./catalog -n chart-lab
# image catalog-api:3.1.0, containerPort 8080, targetPort 8080, replicas 1
```

The scaffold set containerPort from the Service port, which is 80. That is wrong for catalog-api. After the edit, the container port and the Service target port both come from service targetPort. helm template renders the objects locally. The object names stay catalog when the release name is catalog.

### Install and read the first response

```bash
kubectl apply -f namespace.yaml
helm install catalog ./catalog -n chart-lab
# STATUS: deployed, REVISION: 1, Install complete
kubectl rollout status deployment/catalog -n chart-lab --timeout=90s
helm list -n chart-lab
# revision 1, chart catalog-0.1.0, app version 3.1.0
kubectl apply -f client.yaml
kubectl wait --for=condition=Ready pod/chart-client -n chart-lab --timeout=90s
kubectl get deploy,svc,pods -n chart-lab
# catalog 1/1
sleep 3
kubectl exec -n chart-lab chart-client -- wget -qO- http://catalog; echo
# {"service": "catalog-api", "version": "3.0.0", "host": "catalog-...", "items": 3}
```

The install succeeds and Helm reports app version 3.1.0, but the response is version 3.0.0. This template does not set APP_VERSION, so the process reports its built-in default, 3.0.0. A deployed release is not proof that the application reports the version you intended.

### Add APP_VERSION and upgrade

```bash
cp steps/final/templates/deployment.yaml catalog/templates/deployment.yaml
nl -ba catalog/templates/deployment.yaml | sed -n '40,50p'
# env APP_VERSION value: {{ .Chart.AppVersion | quote }}
helm upgrade catalog ./catalog -n chart-lab
# REVISION: 2, Upgrade complete
kubectl rollout status deployment/catalog -n chart-lab --timeout=90s
helm history catalog -n chart-lab
# 1 superseded Install complete
# 2 deployed Upgrade complete
sleep 3
kubectl get deploy,pods -n chart-lab
# catalog 1/1
kubectl exec -n chart-lab chart-client -- wget -qO- http://catalog; echo
# {"service": "catalog-api", "version": "3.1.0", "host": "catalog-...", "items": 3}
```

APP_VERSION is set to the chart appVersion, quoted. Because appVersion is 3.1.0, the container receives APP_VERSION 3.1.0. The upgrade creates revision 2. The image did not change. The new env line is what changed the response to version 3.1.0.

### Package the chart

```bash
helm package ./catalog
# Successfully packaged chart and saved it to: .../catalog-0.1.0.tgz
ls -l catalog-0.1.0.tgz
tar -tzf catalog-0.1.0.tgz
helm show chart ./catalog-0.1.0.tgz
# appVersion: 3.1.0, version: 0.1.0
```

The archive name uses the chart name and the chart version 0.1.0. Packaging stores the chart files. It does not install anything.

## Lesson 64 CRDs and Operators: Extend the Kubernetes API and Install an Operator

Lesson 64 uses the fluency kind cluster and /tmp/l31-kubeconfig. Namespace crd-lab. The manifests are in stage-11/lesson-64.

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-11/lesson-64
ls -la
kubectl get crd
kubectl get crd certificates.cert-manager.io -o jsonpath='{.spec.group} {.spec.scope} {.spec.names.kind} {.spec.versions[0].name}'; echo
# cert-manager.io Namespaced Certificate v1
kubectl api-resources --api-group=cert-manager.io
# certificates, certificaterequests, and issuers are namespaced; clusterissuers is not
```

A CustomResourceDefinition adds a kind that the cluster did not ship with. cert-manager already installed its own definitions, so the list includes certificates.cert-manager.io.

### Define the CatalogApp CRD

```bash
nl -ba catalogapp-crd.yaml
kubectl apply -f catalogapp-crd.yaml
# customresourcedefinition.apiextensions.k8s.io/catalogapps.academy.emmanuelcorels.com created
kubectl get crd catalogapps.academy.emmanuelcorels.com
# Namespaced v1(storage)
kubectl api-resources --api-group=academy.emmanuelcorels.com
# catalogapps capp academy.emmanuelcorels.com/v1 true CatalogApp
```

The metadata name is the plural, a dot, and the group. The schema requires spec.image, a string, and spec.replicas, an integer with a minimum of 1. The status subresource lets a controller write observedReplicas without changing spec. The printer columns show Image, Replicas, and Observed.

### Create a CatalogApp and reject a missing field

```bash
kubectl apply -f namespace.yaml
# namespace/crd-lab created
nl -ba catalogapp.yaml
# image catalog-api:3.1.0, replicas 1
kubectl apply -f catalogapp.yaml
# catalogapp.academy.emmanuelcorels.com/catalog created
kubectl get catalogapps -n crd-lab
# catalog catalog-api:3.1.0 1, Observed empty
kubectl apply -f catalogapp-invalid.yaml
# The CatalogApp "catalog-invalid" is invalid: spec.replicas: Required value
```

The custom resource is stored, but Observed is empty because no controller has written status. A CatalogApp without replicas is rejected by the schema on the CustomResourceDefinition.

### Install the catalog operator

```bash
nl -ba operator-rbac.yaml
kubectl apply -f operator-rbac.yaml
# serviceaccount, role, and rolebinding catalog-operator created
kubectl create configmap catalog-operator -n crd-lab --from-file=catalog_operator.py=catalog_operator.py --dry-run=client -o yaml | kubectl apply -f -
nl -ba operator-deploy.yaml
kubectl apply -f operator-deploy.yaml
kubectl rollout status deployment/catalog-operator -n crd-lab --timeout=90s
kubectl logs -n crd-lab deploy/catalog-operator --tail=20
# created deployment catalogapp-catalog replicas 1 image catalog-api:3.1.0 status 201
# status catalog observedReplicas 0 status 200
# status catalog observedReplicas 1 status 200
kubectl get deploy,pods,catalogapps -n crd-lab
# catalog-operator 1/1, catalogapp-catalog 1/1, CatalogApp replicas 1 observed 1
```

The Role can read and update catalogapps and catalogapps/status, and it can create and update Deployments. The operator watches CatalogApps, creates Deployment catalogapp-catalog, and writes observedReplicas from ready replicas.

### Change the CatalogApp and watch the operator reconcile

```bash
nl -ba catalogapp-scale.yaml
# replicas: 2
kubectl apply -f catalogapp-scale.yaml
# catalogapp.academy.emmanuelcorels.com/catalog configured
kubectl get deploy,pods,catalogapps -n crd-lab
# catalogapp-catalog 2/2, CatalogApp replicas 2 observed 2
kubectl logs -n crd-lab deploy/catalog-operator --tail=20
# updated deployment catalogapp-catalog replicas 2 image catalog-api:3.1.0 status 200
# status catalog observedReplicas 2 status 200
```

The custom resource changed first. The operator then updated the Deployment and wrote the observed count back to status.

### Read cert-manager as a production operator

```bash
kubectl get deploy,pods -n cert-manager
# cert-manager, cert-manager-cainjector, and cert-manager-webhook 1/1
kubectl get crd | grep cert-manager
# six definitions: certificaterequests, certificates, challenges, clusterissuers, issuers, orders
kubectl get certificate catalog-ca -n cert-manager
# catalog-ca True catalog-ca
kubectl get clusterissuer
# catalog-ca True, selfsigned True
```

cert-manager watches Certificate objects and writes the Secret and the Ready condition, the same pattern as the catalog operator writing a Deployment and observedReplicas.


## Lesson 65 API Deprecations: apiVersion Changes, Release Notes and Checking with Pluto

### Read the apiVersions this cluster serves

```bash
ls -la
kubectl version
# Client Version: v1.38.0
# Server Version: v1.37.0
kubectl api-versions | grep -E '^(apps/|extensions/|batch/|policy/|networking.k8s.io/)'
# apps/v1
# batch/v1
# networking.k8s.io/v1
# policy/v1
nl -ba deployment-current.yaml
# apiVersion: apps/v1
# kind: Deployment
# name: catalog-current
```

apiVersion is the group and version the API server uses to read the object. This cluster serves apps/v1 for Deployments. extensions/v1beta1 is absent from the served list.

### Apply a removed apiVersion and read the rejection

```bash
nl -ba deployment-removed.yaml
# apiVersion: extensions/v1beta1
kubectl apply -f namespace.yaml
# namespace/api-lab created
kubectl apply -f deployment-removed.yaml
# no matches for kind "Deployment" in version "extensions/v1beta1"
kubectl apply -f ingress-removed.yaml
# no matches for kind "Ingress" in version "networking.k8s.io/v1beta1"
kubectl apply -f deployment-current.yaml
# deployment.apps/catalog-current created
```

The kind is still Deployment, but the version was removed in Kubernetes v1.16.0. After removal, the API server rejects the old apiVersion even when the rest of the YAML looks familiar. apps/v1 is still served, so catalog-current is created.

### Scan the lab files with Pluto

```bash
pluto version
# Version:5.24.7
pluto detect-files -d .
# catalog-cron CronJob batch/v1beta1 replacement batch/v1
# catalog-removed Deployment extensions/v1beta1 replacement apps/v1
# catalog-ingress Ingress networking.k8s.io/v1beta1 replacement networking.k8s.io/v1
# catalog-pdb PodDisruptionBudget policy/v1beta1 replacement policy/v1
# exit 3
```

Pluto checks manifests for apiVersions Kubernetes has deprecated or removed. Four objects are reported. The scan exits with status 3 because removed apiVersions were found. deployment-current.yaml is not reported, because apps/v1 is current.

### Read deprecated-in and removed-in

```bash
pluto detect-files -d . -o wide
# catalog-removed deprecated v1.9.0 removed v1.16.0 replacement apps/v1 available v1.9.0
# catalog-ingress deprecated v1.19.0 removed v1.22.0
# catalog-cron and catalog-pdb deprecated v1.21.0 removed v1.25.0
pluto list-versions | sed -n '1,12p'
# Deployment extensions/v1beta1 v1.9.0 v1.16.0 apps/v1
# Ingress networking.k8s.io/v1beta1 v1.19.0 v1.22.0 networking.k8s.io/v1
```

The wide columns are the release history Pluto records. Deprecated means the version still works but should be replaced. Removed means the API server no longer serves it.

### Replace the removed apiVersions and apply the fixes

```bash
nl -ba deployment-fixed.yaml
# apiVersion: apps/v1
nl -ba ingress-fixed.yaml
# apiVersion: networking.k8s.io/v1
# pathType: Prefix
kubectl apply -f deployment-fixed.yaml
# deployment.apps/catalog-removed created
kubectl apply -f ingress-fixed.yaml
# ingress.networking.k8s.io/catalog-ingress created
kubectl apply -f cronjob-fixed.yaml
# cronjob.batch/catalog-cron created
kubectl apply -f pdb-fixed.yaml
# poddisruptionbudget.policy/catalog-pdb created
kubectl get deploy,ingress,cronjob,pdb -n api-lab
# catalog-current 1/1 and catalog-removed 1/1
```

apps/v1 requires the selector to match the template labels. The Ingress replacement uses networking.k8s.io/v1 and names pathType. The CronJob replacement is batch/v1, and the PodDisruptionBudget replacement is policy/v1.

### Scan the cluster for deprecated APIs

```bash
pluto detect-all-in-cluster
# There were no resources found with known deprecated apiVersions.
pluto detect-api-resources
# There were no resources found with known deprecated apiVersions.
```

The live objects use the replacement versions, so the cluster scan is clean. The removed files are still on disk, so a file scan can still find them. Check the manifests you are about to apply, and check the objects already stored in the cluster.

## Lesson 66 Troubleshooting Drill: Failed Helm Upgrades, Bad Overlays and Stuck CRDs

### Read the challenge and the broken baseline

```bash
ls -la
cat challenge/README.md
helm list -n drill66-lab
# catalog revision 2 failed
kubectl get deploy -n drill66-lab
# catalog 1/1, dev-catalog 0/1
kubectl get crd drillitems.academy.example
# drillitems.academy.example is still present
```

Start with the challenge. The Helm release is failed, the dev Deployment is unavailable, and the CustomResourceDefinition is still listed after deletion was requested. Diagnose each failure before you apply a fix.

### Diagnose the failed Helm upgrade

```bash
helm history catalog -n drill66-lab
# revision 1 deployed, Install complete
# revision 2 failed, upgrade failed because Deployment catalog was not ready
helm get values catalog -n drill66-lab --revision 2
# tag 9.9.9, replicaCount 1
kubectl get pods -n drill66-lab
kubectl describe pods -n drill66-lab -l app.kubernetes.io/instance=catalog
# waiting Pod image catalog-api:9.9.9, Reason ImagePullBackOff
# previous Pod stays Running on catalog-api:3.1.0
```

Revision 2 asked for image tag 9.9.9, which cannot be pulled. Helm waited for the new Pod to become ready and marked the upgrade failed. The previous Pod stayed Running, so the release still has a healthy replica from revision 1.

### Roll back the failed Helm upgrade

```bash
cat solution/README.md
helm rollback catalog 1 -n drill66-lab --wait --timeout 90s
# Rollback was a success! Happy Helming!
helm history catalog -n drill66-lab
# revision 1 superseded, revision 2 failed, revision 3 deployed, Rollback to 1
helm list -n drill66-lab
# catalog revision 3 deployed
kubectl get deploy catalog -n drill66-lab -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
# catalog-api:3.1.0
```

A rollback restores the earlier revision and records that restore as a new revision. Revision 3 is the rollback to revision 1, and Deployment catalog is back on catalog-api:3.1.0.

### Diagnose the bad dev overlay

```bash
nl -ba overlays/dev/kustomization.yaml
nl -ba overlays/dev/bad-patch.yaml
# container name catalog-api-typo, image catalog-api:3.2.0
kubectl get deploy dev-catalog -n drill66-lab -o jsonpath='{range .spec.template.spec.containers[*]}{.name}{" "}{.image}{"\n"}{end}'
# catalog-api-typo catalog-api:3.2.0
# catalog-api catalog-api:3.1.0
kubectl logs -n drill66-lab deploy/dev-catalog --all-containers --prefix --tail=20
# catalog-api fails with OSError: [Errno 98] Address in use
```

The patch names the wrong container. Kubernetes matches containers by name, so the patch adds catalog-api-typo instead of changing catalog-api. Both containers try to listen on port 8080, and the original container fails because that port is already in use.

### Fix the overlay from the solution and verify

```bash
nl -ba solution/fixed-patch.yaml
# container name catalog-api, image catalog-api:3.2.0
cp solution/fixed-patch.yaml overlays/dev/bad-patch.yaml
kubectl apply -k overlays/dev
kubectl get deploy dev-catalog -n drill66-lab -o jsonpath='{range .spec.template.spec.containers[*]}{.name}{" "}{.image}{"\n"}{end}'
# catalog-api catalog-api:3.2.0
kubectl get deploy,pods -n drill66-lab
# dev-catalog 1/1, new Pod 1/1 Running
```

The solution patch uses the real container name. The overlay then changes the image instead of adding a second container, and dev-catalog becomes available.

### Diagnose and release the stuck CRD

```bash
kubectl get crd drillitems.academy.example
kubectl get crd drillitems.academy.example -o jsonpath='deletionTimestamp={.metadata.deletionTimestamp}{"\n"}'
kubectl get drillitems -n drill66-lab
kubectl get drillitem catalog-item -n drill66-lab -o jsonpath='finalizers={.metadata.finalizers}{"\n"}'
# finalizers=["academy.example/hold"]
kubectl patch drillitem catalog-item -n drill66-lab --type=json -p '[{"op":"remove","path":"/metadata/finalizers"}]'
kubectl get crd drillitems.academy.example
# not found
kubectl get drillitems -n drill66-lab
# the server could not find the requested resource
```

The CRD is marked for deletion, but DrillItem catalog-item still has finalizer academy.example/hold. That finalizer holds the custom resource, so the CRD stays terminating. Removing the finalizer lets the custom resource go, and the CRD deletion finishes.
---

## Lesson 67: Prepare Linux Nodes for kubeadm: Runtime, Swap, Kernel Modules and sysctls

Prepare the isolated control-plane node `kubeadm-cp` with containerd 2.4.4, runc 1.6.1, systemd cgroups, swap off, and bridge/forwarding sysctls before running `kubeadm init`.

### Verify staged packages and install containerd 2.4.4 and runc 1.6.1

```bash
ls -lh /root/packages
# containerd-2.4.4-linux-amd64.tar.gz, containerd.service, kubeadm, kubectl, kubelet, runc.amd64
tar -C /usr/local -xzf /root/packages/containerd-2.4.4-linux-amd64.tar.gz
install -m 0755 /root/packages/runc.amd64 /usr/local/sbin/runc
install -m 0644 /root/packages/containerd.service /etc/systemd/system/containerd.service
containerd --version
# containerd github.com/containerd/containerd/v2 v2.4.4
runc --version
# runc version 1.6.1
```

Kubernetes 1.35 was the last release supporting containerd 1.x. Installing containerd 2.4.4 and runc 1.6.1 aligns the node with Kubernetes 1.38.0.

### Configure SystemdCgroup and verify kernel sysctls and swap

```bash
mkdir -p /etc/containerd
containerd config default > /etc/containerd/config.toml
sed -i 's/SystemdCgroup = false/SystemdCgroup = true/' /etc/containerd/config.toml
grep -n "SystemdCgroup" /etc/containerd/config.toml
# SystemdCgroup = true
systemctl daemon-reload && systemctl enable --now containerd
systemctl is-active containerd && systemctl is-enabled containerd
# active / enabled
swapon --show
# (empty — swap disabled)
sysctl net.bridge.bridge-nf-call-iptables net.bridge.bridge-nf-call-ip6tables net.ipv4.ip_forward
# all 1
```

Setting `SystemdCgroup = true` ensures containerd and kubelet share the same cgroup driver. Keeping swap disabled prevents kubelet preflight failure, and the sysctls enable pod bridge filtering and IPv4 forwarding.

---

## Lesson 68: Build a Kubernetes Cluster with kubeadm and Install a CNI Plugin

Initialize `kubeadm-cp` on Kubernetes v1.37.4 (keeping v1.38.0 binaries staged in `/root/k8s-1.38.0` for Lesson 70) and install Flannel v0.29.0 with the `host-gw` backend.

### Verify staged v1.37.4 binaries, CNI plugins, and kubelet resolver

```bash
kubeadm version -o short && kubelet --version
# v1.37.4 / Kubernetes v1.37.4
ls /opt/cni/bin
# bandwidth bridge dhcp dummy firewall host-device host-local ipvlan loopback macvlan portmap ptp ...
cat /etc/default/kubelet
# KUBELET_EXTRA_ARGS=--resolv-conf=/etc/resolv-kubelet.conf
cat /etc/resolv-kubelet.conf
# nameserver 198.18.0.53
```

Pointing kubelet at `/etc/resolv-kubelet.conf` avoids CoreDNS crash-looping on Docker's loopback `127.0.0.11` resolver, and extracting the reference CNI plugins v1.10.0 ensures `bridge` and `host-local` exist in `/opt/cni/bin`.

### Initialize the control plane and install Flannel host-gw

```bash
kubeadm init --kubernetes-version=v1.37.4 --pod-network-cidr=10.244.0.0/16 --apiserver-advertise-address=172.17.0.2
# Your Kubernetes control-plane has initialized successfully!
export KUBECONFIG=/etc/kubernetes/admin.conf
kubectl apply -f /root/flannel-host-gw.yaml
kubectl get nodes -o wide
# kubeadm-cp   Ready   control-plane   v1.37.4   172.17.0.2   containerd://2.4.4
kubectl get pods -A -o wide
# kube-flannel, coredns, etcd, kube-apiserver, kube-controller-manager, kube-proxy, kube-scheduler all 1/1 Running
```

`--pod-network-cidr=10.244.0.0/16` matches Flannel's subnet allocation. Using `host-gw` creates direct Layer 2 routes across the shared bridge so pods communicate without VXLAN encapsulation.

---

## Lesson 69: Join Worker Nodes, Manage kubeadm Certificates and Reset a Node Safely

Join spare worker `kubeadm-w3` (`172.17.0.5`), prove cross-node DNS and Service networking, inspect kubeadm certificates, and safely cordon, drain, reset, and remove `kubeadm-w3`.

### Generate a join command and join kubeadm-w3

```bash
# On kubeadm-cp:
kubeadm token create --print-join-command
# kubeadm join 172.17.0.2:6443 --token <token> --discovery-token-ca-cert-hash sha256:<hash>

# On kubeadm-w3:
kubeadm join 172.17.0.2:6443 --token <token> --discovery-token-ca-cert-hash sha256:<hash>
# This node has joined the cluster!
```

`kubeadm token create --print-join-command` creates a short-lived bootstrap token and prints the SHA-256 CA pin so the worker verifies the control plane's identity before joining.

### Verify worker networking and inspect kubeadm certificates

```bash
kubectl get nodes -o wide
# kubeadm-cp, kubeadm-w2, kubeadm-w3 all Ready on v1.37.4
kubectl run netcheck --image=docker.io/library/busybox:1.37 --image-pull-policy=IfNotPresent --restart=Never \
  --overrides='{"spec":{"nodeName":"kubeadm-w3"}}' -- \
  sh -c 'nslookup kubernetes.default.svc.cluster.local && wget -qO- --no-check-certificate https://10.96.0.1:443/healthz && echo'
kubectl logs netcheck
# resolves kubernetes.default.svc.cluster.local -> 10.96.0.1 via 10.96.0.10:53, prints ok
kubectl delete pod netcheck

kubeadm certs check-expiration
# leaf certificates expire in 364d (Jan 02, 2028); CAs expire in 9y (Dec 30, 2036)
```

Running `netcheck` pinned to `kubeadm-w3` proves Flannel routing, `kube-proxy` nftables Service rules, and CoreDNS all work from the newly joined node.

### Safely cordon, drain, reset, and delete kubeadm-w3

```bash
kubectl cordon kubeadm-w3
kubectl drain kubeadm-w3 --ignore-daemonsets --delete-emptydir-data
# On kubeadm-w3:
kubeadm reset -f
# Back on kubeadm-cp:
kubectl delete node kubeadm-w3
kubectl get nodes -o wide
# kubeadm-cp and kubeadm-w2 remain Ready on v1.37.4
```

Cordoning prevents new scheduling, draining evicts workloads gracefully, `kubeadm reset -f` cleans local node state and certificates, and `kubectl delete node` removes the stale Node object from etcd.

---

## Lesson 70: Upgrade a kubeadm Cluster One Minor Version at a Time

Upgrade the two-node cluster (`kubeadm-cp` and `kubeadm-w2`) from Kubernetes `v1.37.4` to `v1.38.0` in the official kubeadm upgrade order.

### Inspect starting v1.37.4 cluster, upgrade kubeadm, and run kubeadm upgrade plan

```bash
kubectl get nodes -o wide
# kubeadm-cp (172.17.0.2) and kubeadm-w2 (172.17.0.4) Ready on v1.37.4, containerd://2.4.4
kubectl version
# Client Version: v1.37.4 / Server Version: v1.37.4
ls -lh /root/k8s-1.38.0
# kubeadm, kubectl, kubelet staged on both nodes

install -m 0755 /root/k8s-1.38.0/kubeadm /usr/local/bin/kubeadm && kubeadm version -o short
# v1.38.0
kubeadm upgrade plan v1.38.0
# kube-apiserver, kube-controller-manager, kube-scheduler, kube-proxy: v1.37.4 -> v1.38.0
# CoreDNS: v1.14.6 -> v1.15.0 | etcd: 3.7.0-0 -> 3.7.3-0 | MANUAL UPGRADE REQUIRED: no
```

Always upgrade `kubeadm` first and run `kubeadm upgrade plan` before changing anything so you verify target versions, etcd/CoreDNS upgrades, and component config compatibility.

### Apply the control-plane upgrade, then drain and upgrade kubelet and kubectl on kubeadm-cp

```bash
kubeadm upgrade apply v1.38.0 --yes
# [upgrade] SUCCESS! A control plane node of your cluster was upgraded to "v1.38.0".
# Automatically upgrades etcd, apiserver, controller-manager, scheduler, CoreDNS, kube-proxy (preserving mode: nftables) and renews leaf certs.

kubectl drain kubeadm-cp --ignore-daemonsets --delete-emptydir-data
systemctl stop kubelet && install -m 0755 /root/k8s-1.38.0/kubelet /usr/local/bin/kubelet \
  && install -m 0755 /root/k8s-1.38.0/kubectl /usr/local/bin/kubectl \
  && systemctl daemon-reload && systemctl start kubelet
kubectl uncordon kubeadm-cp
kubectl get nodes -o wide
# kubeadm-cp Ready v1.38.0 | kubeadm-w2 Ready v1.37.4 (valid one-minor version skew)
```

### Upgrade worker node kubeadm-w2 and verify the completed v1.38.0 cluster

```bash
# On kubeadm-w2:
install -m 0755 /root/k8s-1.38.0/kubeadm /usr/local/bin/kubeadm && kubeadm version -o short
kubeadm upgrade node

# From kubeadm-cp:
kubectl drain kubeadm-w2 --ignore-daemonsets --delete-emptydir-data

# On kubeadm-w2:
systemctl stop kubelet && install -m 0755 /root/k8s-1.38.0/kubelet /usr/local/bin/kubelet \
  && install -m 0755 /root/k8s-1.38.0/kubectl /usr/local/bin/kubectl \
  && systemctl daemon-reload && systemctl start kubelet

# From kubeadm-cp:
kubectl uncordon kubeadm-w2
kubectl get nodes -o wide && kubectl version && kubectl get pods -A -o wide
# Both nodes Ready on v1.38.0; Client & Server v1.38.0; all 10 pods 1/1 Running
kubeadm certs check-expiration
# All leaf certs renewed to exact upgrade timestamp + 1 year
kubectl run upgcheck --image=docker.io/library/busybox:1.37 --image-pull-policy=IfNotPresent --restart=Never \
  --overrides='{"spec":{"nodeName":"kubeadm-w2"}}' -- \
  sh -c 'nslookup kubernetes.default.svc.cluster.local && wget -qO- --no-check-certificate https://10.96.0.1:443/healthz && echo'
kubectl get pod upgcheck -o wide && kubectl logs upgcheck
# resolves 10.96.0.1 via 10.96.0.10:53 and prints ok
kubectl delete pod upgcheck
```

Workers always run `kubeadm upgrade node` (never `upgrade apply`), followed by draining, upgrading `kubelet` and `kubectl`, restarting `kubelet`, and uncordoning.

---

### Lesson 71: Back Up and Restore etcd with etcdctl Snapshots

- **Inspect the etcd static Pod manifest for TLS paths, peer identity, and data directory**
  ```bash
  nl -ba /etc/kubernetes/manifests/etcd.yaml | sed -n '14,34p;74,93p'
  ```
  Shows the `--cert-file`, `--key-file`, `--trusted-ca-file`, `--initial-advertise-peer-urls`, `--name`, and hostPath `/var/lib/etcd` values required for authenticated `etcdctl` calls and offline `etcdutl` restores.

- **Verify etcdctl / etcdutl versions and endpoint health**
  ```bash
  etcdctl version && etcdutl version
  etcdctl --endpoints=https://127.0.0.1:2379 \
    --cacert=/etc/kubernetes/pki/etcd/ca.crt \
    --cert=/etc/kubernetes/pki/etcd/server.crt \
    --key=/etc/kubernetes/pki/etcd/server.key \
    endpoint health
  ```
  Confirms `etcdctl` and `etcdutl` `3.7.3` match the static Pod and that `https://127.0.0.1:2379` is healthy over mutual TLS.

- **Create sentinel workloads before taking the snapshot**
  ```bash
  kubectl create namespace etcd-backup-demo
  kubectl -n etcd-backup-demo create configmap release-info --from-literal=version=2027.71 --from-literal=owner=academy
  kubectl -n etcd-backup-demo create deployment sentinel --image=registry.k8s.io/pause:3.10.2
  kubectl -n etcd-backup-demo rollout status deployment/sentinel --timeout=60s
  ```
  Creates known objects (`release-info` ConfigMap and `sentinel` Deployment) that prove full state recovery after restore.

- **Take and verify an online etcd snapshot**
  ```bash
  etcdctl --endpoints=https://127.0.0.1:2379 \
    --cacert=/etc/kubernetes/pki/etcd/ca.crt \
    --cert=/etc/kubernetes/pki/etcd/server.crt \
    --key=/etc/kubernetes/pki/etcd/server.key \
    snapshot save /root/etcd-backup-l71.db
  etcdutl snapshot status /root/etcd-backup-l71.db -w table
  ```
  Saves a consistent point-in-time BoltDB snapshot without stopping the cluster and prints hash, revision, total keys, and total size.

- **Simulate an accidental namespace deletion**
  ```bash
  kubectl delete namespace etcd-backup-demo --wait=true
  kubectl get namespace etcd-backup-demo
  ```
  Removes the namespace and its objects from the live API server so the restore has real data to recover.

- **Restore offline to a fresh data directory, repoint etcd.yaml, and flush the API server watch cache**
  ```bash
  rm -rf /var/lib/etcd-restore
  etcdutl snapshot restore /root/etcd-backup-l71.db \
    --data-dir=/var/lib/etcd-restore \
    --name=kubeadm-cp \
    --initial-cluster=kubeadm-cp=https://172.17.0.2:2380 \
    --initial-advertise-peer-urls=https://172.17.0.2:2380
  cp /etc/kubernetes/manifests/etcd.yaml /root/etcd.yaml.pre-restore
  sed -i 's|path: /var/lib/etcd$|path: /var/lib/etcd-restore|' /etc/kubernetes/manifests/etcd.yaml
  kill -TERM $(pidof kube-apiserver)
  ```
  Rebuilds a fresh etcd data directory with matching member metadata, triggers kubelet to restart the static etcd Pod against `/var/lib/etcd-restore`, and restarts `kube-apiserver` so its in-memory watch cache reloads the restored state.

- **Verify recovered workloads and cluster health**
  ```bash
  kubectl get nodes -o wide
  kubectl -n etcd-backup-demo get configmap release-info -o yaml
  kubectl -n etcd-backup-demo get pods -o wide
  etcdctl --endpoints=https://127.0.0.1:2379 \
    --cacert=/etc/kubernetes/pki/etcd/ca.crt \
    --cert=/etc/kubernetes/pki/etcd/server.crt \
    --key=/etc/kubernetes/pki/etcd/server.key \
    endpoint status -w table
  ```
  Confirms both `kubeadm-cp` and `kubeadm-w2` are `Ready` on `v1.38.0`, `release-info` and `sentinel` are back, and etcd is healthy on the restored data directory.

---

### Lesson 72: Highly Available Control Planes: Stacked etcd, External etcd, Load Balancers

- **Start the HAProxy Layer-4 TCP load balancer fronting port 6443**
  ```bash
  docker run -d --name ha-lb --hostname ha-lb --network kubeadm-stage12 --ip 172.17.0.10 \
    -v ./lab/haproxy.cfg:/usr/local/etc/haproxy/haproxy.cfg:ro haproxy:3.1-alpine
  nl -ba ./lab/haproxy.cfg | sed -n '14,32p'
  ```
  Runs HAProxy in `mode tcp` (TLS passthrough) with `option tcp-check` so Kubernetes mTLS terminates directly at the API servers while dead backends are automatically removed.

- **Initialize the first control-plane node with controlPlaneEndpoint and uploaded certificates**
  ```bash
  kubeadm init --config=/root/kubeadm-ha-stacked.yaml --upload-certs
  kubectl -n kube-system get secret kubeadm-certs
  ```
  Sets `controlPlaneEndpoint: "172.17.0.10:6443"`, signs the API server certificate for both the node IP and VIP, and uploads encrypted shared CA material into Secret `kubeadm-certs` (2-hour TTL).

- **Join additional stacked-etcd control-plane nodes**
  ```bash
  kubeadm join 172.17.0.10:6443 --token <token> \
    --discovery-token-ca-cert-hash sha256:<hash> \
    --control-plane --certificate-key <64-hex-key>
  kubectl get nodes -o wide && kubectl -n kube-system get pods -o wide
  ```
  Downloads shared CA certs from `kubeadm-certs`, mints node-local certs, joins each node to the stacked `etcd 3.7.3` Raft cluster, and starts all four control-plane static Pods on `ha-cp2` and `ha-cp3`.

- **Inspect 3-member Raft quorum and active-standby leader Leases**
  ```bash
  etcdctl --endpoints=https://172.17.0.11:2379,https://172.17.0.12:2379,https://172.17.0.13:2379 \
    --cacert=/etc/kubernetes/pki/etcd/ca.crt --cert=/etc/kubernetes/pki/etcd/server.crt \
    --key=/etc/kubernetes/pki/etcd/server.key member list -w table
  etcdctl --endpoints=https://172.17.0.11:2379,https://172.17.0.12:2379,https://172.17.0.13:2379 \
    --cacert=/etc/kubernetes/pki/etcd/ca.crt --cert=/etc/kubernetes/pki/etcd/server.crt \
    --key=/etc/kubernetes/pki/etcd/server.key endpoint status -w table
  kubectl -n kube-system get lease kube-controller-manager kube-scheduler -o wide
  ```
  Verifies all three stacked etcd members are healthy on the same Raft index with one elected leader, and shows which control-plane node currently holds the controller-manager and scheduler Leases.

- **Trigger a live failover and verify automatic Raft and Lease re-election**
  ```bash
  docker stop ha-cp1
  kubectl cluster-info && kubectl get nodes -o wide
  etcdctl --endpoints=https://172.17.0.12:2379,https://172.17.0.13:2379 \
    --cacert=/etc/kubernetes/pki/etcd/ca.crt --cert=/etc/kubernetes/pki/etcd/server.crt \
    --key=/etc/kubernetes/pki/etcd/server.key endpoint status -w table
  kubectl -n kube-system get lease kube-controller-manager kube-scheduler -o wide
  ```
  Proves that losing `ha-cp1` drops only one HAProxy backend while `kubectl` stays up via `172.17.0.10:6443`, etcd elects a new leader on a higher Raft term (2-of-3 quorum), and Leases fail over automatically.

- **Recover the failed node and compare external etcd configuration**
  ```bash
  docker start ha-cp1
  etcdctl --endpoints=https://172.17.0.11:2379,https://172.17.0.12:2379,https://172.17.0.13:2379 \
    --cacert=/etc/kubernetes/pki/etcd/ca.crt --cert=/etc/kubernetes/pki/etcd/server.crt \
    --key=/etc/kubernetes/pki/etcd/server.key endpoint health -w table
  nl -ba ./lab/kubeadm-ha-external-etcd.yaml
  ```
  Brings `ha-cp1` back to 3/3 etcd health and HAProxy rotation, and compares `etcd.local` (stacked) against `etcd.external.endpoints` + mTLS paths for dedicated external etcd clusters.

---

## Lesson 73: Extension Interfaces: CRI, CNI and CSI, and How Plugins Attach to Kubernetes

### Commands Used in This Lesson

1. **Inspect kubelet CRI configuration and containerd Unix gRPC socket**
   ```bash
   grep -E "containerRuntimeEndpoint|cgroupDriver" /var/lib/kubelet/config.yaml
   ls -la /run/containerd/containerd.sock && /usr/local/bin/containerd --version
   ```
   - **Why:** Verifies that `kubelet` speaks CRI over `unix:///run/containerd/containerd.sock` with `cgroupDriver: systemd` to `containerd v2.4.4`.

2. **Inspect containerd namespaces, pause sandboxes, runc shims, and cached images**
   ```bash
   /usr/local/bin/ctr namespaces list
   /usr/local/bin/ctr -n k8s.io containers list | head -14
   /usr/local/bin/ctr -n k8s.io images list -q | head -10
   ```
   - **Why:** Shows Kubernetes workloads isolated in the `k8s.io` namespace, each Pod backed by a `pause:3.10.2` sandbox container and `io.containerd.runc.v2` shim.

3. **Inspect CNI plugin chain configuration and executable binaries**
   ```bash
   ls -la /etc/cni/net.d/ && cat /etc/cni/net.d/10-flannel.conflist
   ls -la /opt/cni/bin/
   ```
   - **Why:** Shows how the container runtime reads the first alphabetical config (`10-flannel.conflist`, `cniVersion: 1.0.0`) and executes binaries in `/opt/cni/bin/` (`flannel`, `bridge`, `host-local`, `loopback`, `portmap`, `bandwidth`).

4. **Verify per-node PodCIDRs and host networking**
   ```bash
   kubectl get nodes -o custom-columns=NAME:.metadata.name,PODCIDR:.spec.podCIDR,RUNTIME:.status.nodeInfo.containerRuntimeVersion
   ip -br link show && ip route show | head -12
   ```
   - **Why:** Confirms each node's non-overlapping PodCIDR slice and `containerd://2.4.4` runtime alongside host links and pod routes.

5. **Inspect CSI cluster objects, storage API resources, and kubelet plugin sockets**
   ```bash
   kubectl get csinodes,csidrivers,storageclasses -A
   kubectl get csinode ha-cp1 -o yaml
   ls -la /var/lib/kubelet/plugins_registry/ /var/lib/kubelet/plugins/
   kubectl api-resources --api-group=storage.k8s.io
   ```
   - **Why:** Shows how out-of-tree CSI drivers register with `kubelet` via `/var/lib/kubelet/plugins_registry/` and advertise capabilities through `CSINode`, `CSIDriver`, `StorageClass`, and `VolumeAttachment` objects.
