# 2. Dependency Startup and Readiness

[Course index](../../../../README.md)

## Learning objective

Show why start order is not readiness and add a health-aware dependency strategy.

## Materials

- [Initial readiness-lab compose.yaml](resources/01-Initial-readiness-lab-compose.yaml) — Reproduce the start-order-only connection attempt in an isolated Compose project.
- [Health-aware readiness-lab compose.yaml](resources/02-Health-aware-readiness-lab-compose.yaml) — Replace the initial file with a database health check and a health-aware client dependency.
- [check-db.sh](resources/03-check-db.sh) — Make the client’s authenticated connection attempt retry temporarily unavailable database connections and fail clearly after a limit.
- [Readiness demonstration commands](resources/04-Readiness-demonstration-commands.txt) — Run the initial failure test, apply the health-aware version, and test retries during a database restart.

## Check your understanding

The stack no longer treats process start as proof of readiness.

## Next lesson

Next, adapt the stack for local development without copying it.
