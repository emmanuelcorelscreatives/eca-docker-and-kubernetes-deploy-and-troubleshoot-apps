# syntax=docker/dockerfile:1.7
FROM python:3.13-alpine
ARG APP_VERSION=2.7.0
RUN addgroup -g 10001 -S catalog && adduser -u 10001 -S -G catalog -H -s /sbin/nologin catalog
WORKDIR /app
COPY --chown=10001:10001 app.py /app/app.py
ENV APP_VERSION=${APP_VERSION}     PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1
USER 10001:10001
EXPOSE 8080
CMD ["python", "/app/app.py"]
