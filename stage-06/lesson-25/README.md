# Lesson 25: Docker Troubleshooting — Build Failures, Exited Containers, Ports and Volumes

Stage 6 — Docker Security, Supply Chain and Docker Troubleshooting (2027).

## Files
- `app.py` — Catalog API supporting `BIND_HOST`, `PORT`, and `REQUIRE_DB_URL` for live failure reproduction
- `Dockerfile.bad-copy` — Deliberately broken `COPY src/app.py` build failure scenario
- `Dockerfile.fixed` — Working hardened non-root (`USER 10001:10001`) Catalog API Dockerfile
- `Lesson_25_Cheat_Sheet.pdf` — Symptom-first troubleshooting cheat sheet
