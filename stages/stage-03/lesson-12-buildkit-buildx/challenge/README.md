# Stage 3 Finale Challenge (2027): Secure, Cache, and Cross-Build the Catalog App

Start with `Dockerfile.leak` from this folder. Use only the dummy token `demo-token-l12-not-real`.
Run all commands from the parent Lesson 12 resources folder so that `app/` and `requirements.txt` are available.

1. Copy `challenge/Dockerfile.leak` to `Dockerfile.challenge`. Remove the ARG and ENV instructions that carry the dummy token.
2. Replace the builder's dependency installation with a required secret mount named `catalog_token`, combined with a cache mount named `stage3-pip` at `/root/.cache/pip`.
3. Exclude `catalog_token.txt` from the build context.
4. Build the image, check its history, append `itsdangerous==2.2.0` to `requirements.txt`, and rebuild. Confirm pip reuses cached packages.
5. Export a multi-platform OCI archive for `linux/amd64` and `linux/arm64`, using the lesson's `cross_install.py` approach. Inspect the archive.
6. Restore `requirements.txt` to `flask==3.1.0`.

See `solution/` only after attempting the challenge.
