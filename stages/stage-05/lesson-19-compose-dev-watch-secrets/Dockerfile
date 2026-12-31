# Stage 1: prepare application bundle
FROM python:3.12-alpine AS builder
WORKDIR /build
COPY app.py .
RUN python3 -m py_compile app.py

# Stage 2: hardened non-root runtime
FROM python:3.12-alpine
RUN apk add --no-cache postgresql-client \
 && addgroup -g 1000 appgroup \
 && adduser -D -u 1000 -G appgroup appuser
WORKDIR /app
COPY --from=builder --chown=1000:1000 /build/app.py /app/app.py
USER 1000:1000
EXPOSE 8080
CMD ["python3", "/app/app.py"]
