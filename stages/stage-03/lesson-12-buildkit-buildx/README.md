# Lesson 12: BuildKit and Buildx — Build Secrets, Cache Mounts and Multi-Platform Images (2027)

Stage 3 finale of Docker and Kubernetes: Deploy and Troubleshoot Apps (2027), by Emmanuel Corels.

Run the commands in the [Lesson 12 command reference](../../../COMMANDS_AND_EXPLANATIONS.md#lesson-12-buildkit-and-buildx--build-secrets-cache-mounts-and-multi-platform-images-stage-3-finale-2027) from this folder.

- `Dockerfile.base`: the Lesson 11 multi-stage Catalog App.
- `Dockerfile.leak`: demonstrates how ARG and ENV expose a dummy token.
- `Dockerfile.secret`: supplies the token through a required BuildKit secret mount.
- `Dockerfile`: combines the secret mount with a persistent pip cache mount.
- `Dockerfile.multi`, `cross_install.py`, and `inspect_oci.py`: build and inspect linux/amd64 and linux/arm64 images.
- `catalog_token.txt`: contains only the public dummy value `demo-token-l12-not-real`.
- [Cheat sheet PDF](Lesson_12_Cheat_Sheet.pdf)
- [Stage 3 challenge](challenge/README.md) and [solution](solution/README.md)
