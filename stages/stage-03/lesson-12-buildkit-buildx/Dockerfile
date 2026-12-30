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
