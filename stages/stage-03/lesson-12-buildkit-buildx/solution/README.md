# Stage 3 Challenge Solution

Run from `stages/stage-03/lesson-12-buildkit-buildx/`.

`Dockerfile.challenge`: the builder's RUN attaches both mounts. The runtime stage no longer declares ARG BUILD_TOKEN or ENV CATALOG_TOKEN.
`Dockerfile.multi`: builds both platforms and downloads the correct compiled dependencies for each architecture, because MarkupSafe contains architecture-specific code.

```bash
printf 'demo-token-l12-not-real\n' > catalog_token.txt
printf 'flask==3.1.0\n' > requirements.txt
docker buildx build --builder default --network=host --progress=plain -f solution/Dockerfile.challenge --secret id=catalog_token,src=catalog_token.txt -t catalog-stage3:v1 .
echo 'itsdangerous==2.2.0' >> requirements.txt
docker buildx build --builder default --network=host --progress=plain -f solution/Dockerfile.challenge --secret id=catalog_token,src=catalog_token.txt -t catalog-stage3:v1 . 2>&1 | grep -E 'Using cached flask|Successfully installed|ERROR'
docker image history --no-trunc catalog-stage3:v1 --format '{{.CreatedBy}}' | grep demo-token || echo 'No demo token in image history'
docker buildx build --builder catalog-builder --platform linux/amd64,linux/arm64 -f solution/Dockerfile.multi --secret id=catalog_token,src=catalog_token.txt --output type=oci,dest=/tmp/catalog-stage3.tar -t catalog-stage3:multi .
python3 inspect_oci.py /tmp/catalog-stage3.tar
printf 'flask==3.1.0\n' > requirements.txt
```

Why this works: BuildKit unmounts the secret after its RUN step, while the named cache retains downloaded packages outside the image. Cross-building runs pip on BUILDPLATFORM and asks it for wheels matching TARGETARCH. Supply runtime credentials separately when deploying the container.

If the default builder reports that these steps are cached from earlier work, run the challenge builds with `--builder catalog-builder --load` instead of `--builder default`. The cache reuse above was verified on `catalog-builder`: the first build downloaded Flask, and the rebuild printed `Using cached flask-3.1.0-py3-none-any.whl`.
