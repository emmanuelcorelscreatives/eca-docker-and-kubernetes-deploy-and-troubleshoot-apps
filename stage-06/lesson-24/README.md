# Lesson 24: Sign and Verify Container Images with Cosign and Sigstore

Stage 6 — Docker Security, Supply Chain and Docker Troubleshooting (2027).

## Files
- `app.py`, `Dockerfile.hardened` — Approved zero-CVE Catalog API image carried forward from Lesson 23
- `Dockerfile.tampered` — Deliberately tampered 1-line edit used to demonstrate live `cosign verify` rejection (exit code 10)
- `compose.registry.yaml` — Local `registry:2` on `localhost:5050`
- `sbom-cyclonedx.json` — CycloneDX 1.7 SBOM from Lesson 23 attached via `cosign attest --type cyclonedx`
- `Lesson_24_Cheat_Sheet.pdf` — Printable reference sheet

> Never commit `cosign.key` or private key passwords to Git. Generate keys locally with `cosign generate-key-pair`.
