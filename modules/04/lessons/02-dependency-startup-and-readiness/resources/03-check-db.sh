Docker and Kubernetes: Deploy and Troubleshoot Apps — Lesson 2: Dependency Startup and Readiness
Resource: check-db.sh
Purpose: Make the client’s authenticated connection attempt retry temporarily unavailable database connections and fail clearly after a limit.

Save as readiness-lab/check-db.sh. The container runs it through sh, so the host file does not need executable permission.

#!/bin/sh
attempt=1
while [ "$attempt" -le 20 ]; do
  if psql -h db -U demo -d appdb -tAc 'SELECT 1' >/dev/null 2>&1; then
    echo 'client: authenticated query succeeded'
    exit 0
  fi
  echo "client: database unavailable; attempt $attempt of 20"
  attempt=$((attempt + 1))
  sleep 2
done
echo 'client: database unavailable after retries' >&2
exit 1


Verified course plan date: 2026-10-25