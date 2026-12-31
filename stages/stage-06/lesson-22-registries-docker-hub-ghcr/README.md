# Lesson 22: Registries — Tag, Push and Pull Images with Docker Hub and GHCR

**Stage 6: Docker Security, Supply Chain and Docker Troubleshooting (2027)** — Emmanuel Corels Academy

## What You Build & Verify
Continuing from Lesson 21's hardened non-root `catalog-api` image:
- Four-part image naming anatomy (`registry/namespace/repository:tag` and `@sha256:...`) and `docker tag` lightweight pointers.
- Running a real local `registry:2` on `localhost:5050` with zero external credentials.
- **Live TLS Failure & Fix:** pushing to a plain-HTTP non-loopback registry IP reproduces `http: server gave HTTP response to HTTPS client`, explains `daemon.json` `insecure-registries` vs production TLS, and verifies a clean push + Registry v2 HTTP API check.
- Pinning and pulling by immutable SHA-256 digest (`@sha256:...`), verifying non-root UID `10001` traveled intact.
- Safe `docker login --password-stdin` and `credsStore` credential helper patterns for Docker Hub and GitHub Container Registry (`ghcr.io/OWNER/IMAGE:TAG`).
- Multi-architecture `docker buildx build --platform linux/amd64,linux/arm64 --push` inspected with `docker buildx imagetools inspect`.
