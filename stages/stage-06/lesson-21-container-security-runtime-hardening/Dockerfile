FROM python:3.12-alpine
WORKDIR /app
RUN apk add --no-cache libpq \
 && pip install --no-cache-dir psycopg2-binary==2.9.10 \
 && addgroup -g 10001 -S appgroup \
 && adduser -u 10001 -S appuser -G appgroup -h /home/appuser
COPY --chown=10001:10001 app.py .
USER 10001:10001
EXPOSE 8080
CMD ["python3", "app.py"]
