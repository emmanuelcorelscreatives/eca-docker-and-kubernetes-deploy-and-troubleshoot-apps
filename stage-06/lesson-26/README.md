# Lesson 26 — Milestone 3: Ship a Hardened, Scanned, Signed and Digest-Pinned Catalog Image

**Stage 6 Finale** — *Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)*

## What You Build & Verify End to End
1. **Hardened multi-stage non-root Dockerfile** (`Dockerfile.hardened`): Python 3.13 Alpine builder + minimal runtime, `USER 10001:10001`, `pip` stripped from both `/opt/venv` and `/usr/local`, built-in `HEALTHCHECK`.
2. **BuildKit build & local OCI registry push** (`compose.registry.yaml` on `localhost:5060`) capturing the immutable `sha256` digest.
3. **Trivy HIGH/CRITICAL security gate & CycloneDX SBOM**:
   - `Dockerfile.vulnerable` fails with **2,232 vulnerabilities** (2,207 HIGH, 25 CRITICAL).
   - `Dockerfile.hardened` rescans clean with **0 HIGH / 0 CRITICAL** (`exit 0`) and produces a 32-component CycloneDX SBOM.
4. **Cosign digest signing & SBOM attestation**: sign the `sha256` digest, attach the CycloneDX SBOM attestation, and verify both with `cosign.pub`.
5. **Digest-pinned Compose stack with PostgreSQL 16 Alpine** (`compose.yaml`): `image: localhost:5060/catalog-api@sha256:...`, `read_only: true`, `tmpfs: /tmp:size=16m,noexec,nosuid`, `cap_drop: [ALL]`, `no-new-privileges:true`, `mem_limit: 128m`, `cpus: "0.50"`, `pids_limit: 64`.
6. **Live verification & read-only rootfs troubleshooting**: prove `/health` and `/items` with `curl`, inspect runtime guardrails with `docker inspect`, confirm `touch /app/probe.txt` fails with `Read-only file system` (`exit 1`), and verify `/tmp/probe.txt` succeeds (`exit 0`).

## Files
- `app.py` — Catalog API connected to PostgreSQL 16 (`/health` and `/items`)
- `Dockerfile.vulnerable` & `requirements.vuln.txt` — Baseline image that fails the Trivy HIGH/CRITICAL gate
- `Dockerfile.hardened` & `requirements.txt` — Multi-stage non-root runtime image (0 HIGH/CRITICAL)
- `compose.registry.yaml` — Local OCI registry on `127.0.0.1:5060`
- `compose.yaml` — Digest-pinned Catalog API + PostgreSQL 16 stack with runtime guardrails
- `Lesson_26_Cheat_Sheet.pdf` — Printable Milestone 3 reference sheet
