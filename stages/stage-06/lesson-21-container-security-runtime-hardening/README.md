# Lesson 21: Container Security — Non-Root Users, Capabilities, Read-Only Root and Isolation

**Stage 6: Docker Security, Supply Chain and Docker Troubleshooting (2027)** — Emmanuel Corels Academy

This lesson continues the Stage 5 Catalog API and PostgreSQL stack. It compares the original root image with a non-root image, drops Linux capabilities, prevents privilege escalation, and limits processes and memory. A deliberate read-only filesystem failure demonstrates Errno 30; a bounded tmpfs mount restores temporary cache writes while the application directory remains read-only.

## Quick Start

```bash
cp .env.example .env
cp secrets/db_password.txt.example secrets/db_password.txt
# Replace the example value with a local lab password before starting the stack.
chmod 444 secrets/db_password.txt
docker compose up -d --build --wait
```

Local Docker Compose bind-mounts the secret file with its existing host permissions. The lab uses mode 0444 so UID 10001 and the PostgreSQL process can read it. On a shared or production host, place the file in a restricted host directory and use a secret-management approach that grants access only to the intended users. Never commit the actual secret file.

## Lab Commands

Run the following commands in the order listed. The standalone containers are safe to run before starting Compose.

### 1. Root vs Non-Root Users

```bash
docker build --progress=quiet -t catalog-api:root -f Dockerfile.insecure . && docker run --rm catalog-api:root id
cat Dockerfile.insecure Dockerfile
docker build --progress=quiet -t catalog-api:hardened -f Dockerfile . && docker run --rm catalog-api:hardened id
docker run --rm --user 10001:10001 catalog-api:root id
```

### 2. Capabilities and no-new-privileges

```bash
docker run --rm alpine:3.21 grep -E '^(Uid|NoNewPrivs|CapEff):' /proc/1/status
docker run --rm --user 10001:10001 --cap-drop=ALL --security-opt=no-new-privileges:true alpine:3.21 grep -E '^(Uid|NoNewPrivs|CapEff):' /proc/1/status
docker run --rm --cap-drop=ALL --cap-add=NET_BIND_SERVICE --security-opt=no-new-privileges:true alpine:3.21 grep -E '^(NoNewPrivs|CapEff):' /proc/1/status
```

### 3. Read-Only Root Failure and tmpfs Fix

```bash
docker run -d --name ro-broken --read-only --user 10001:10001 --cap-drop=ALL --security-opt=no-new-privileges:true catalog-api:hardened && sleep 1
docker exec ro-broken wget -S -O - http://127.0.0.1:8080/cache-test 2>&1 | grep -E 'HTTP/|Read-only file system'
docker logs --tail 3 ro-broken
docker rm -f ro-broken && docker run -d --name ro-fixed --read-only --tmpfs /tmp:rw,noexec,nosuid,size=32m --user 10001:10001 --cap-drop=ALL --security-opt=no-new-privileges:true catalog-api:hardened && sleep 1
docker exec ro-fixed wget -qO- http://127.0.0.1:8080/cache-test
docker exec ro-fixed sh -c 'touch /app/evil.sh; echo "touch exit code: $?"' && docker rm -f ro-fixed
```

### 4. Resource Limits and Hardened Docker Compose

```bash
docker run --rm --pids-limit 100 --memory 256m alpine:3.21 sh -c 'echo pids.max=$(cat /sys/fs/cgroup/pids.max); echo memory.max=$(cat /sys/fs/cgroup/memory.max)'
docker compose config --quiet && sed -n '/^  api:/,/^    environment:/p' compose.yaml
docker compose up -d --build --wait 2>&1
docker compose ps --format 'table {{.Name}}\t{{.Status}}\t{{.Service}}'
```

### 5. Audit the Running Stack and Clean Up

```bash
docker inspect --format 'User={{.Config.User}} ReadonlyRootfs={{.HostConfig.ReadonlyRootfs}} CapDrop={{.HostConfig.CapDrop}} SecurityOpt={{.HostConfig.SecurityOpt}} PidsLimit={{.HostConfig.PidsLimit}} Memory={{.HostConfig.Memory}}' catalog-stack-api-1
docker compose exec -T api sh -c 'id && grep -E "^(NoNewPrivs|CapEff):" /proc/1/status'
docker run --rm --network catalog-stack_edge-net alpine:3.21 sh -c 'for p in health cache-test items; do wget -qO- http://api:8080/$p; done'
docker compose down -v && docker compose ps -a
```

Use `docker compose down` without `-v` to preserve PostgreSQL data.

## Next Lesson

Lesson 22: Container Registries.
