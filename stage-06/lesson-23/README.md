# Lesson 23: Image Scanning and SBOMs with Docker Scout and Trivy: Fixing Findings

Stage 6 — Docker Security, Supply Chain and Docker Troubleshooting (2027).

## Files
- `app.py` — Catalog API application carried forward from Lessons 21–22
- `Dockerfile.vulnerable` — Outdated `python:3.9.16-bullseye` image (906 MB, 260 CRITICAL / 3,990 HIGH CVEs)
- `Dockerfile.hardened` — Multi-stage `python:3.12-alpine` + `apk upgrade --no-cache` + non-root `USER 10001:10001` (54.5 MB, 0 CRITICAL / 0 HIGH CVEs)
- `compose.registry.yaml` — Local `registry:2` on `localhost:5050` for Buildx attestation pushes
- `ci-scan-gate.yaml` — CI workflow enforcing `trivy image --exit-code 1 --severity HIGH,CRITICAL --ignore-unfixed` and CycloneDX SBOM export
- `Lesson_23_Cheat_Sheet.pdf` — Printable reference sheet
