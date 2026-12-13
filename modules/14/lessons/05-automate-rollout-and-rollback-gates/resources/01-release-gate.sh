Docker and Kubernetes: Deploy and Troubleshoot Apps — Lesson 5: Automate Rollout and Rollback Gates
Resource: release/gate.sh
Purpose: Example gate for an application-only release; adapt the illustrative HTTP routes, response, sentinel, and rollback policy before use. The bounded rollout, undo, and request-failure behavior follow the relevant command references. ([kubernetes.io](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_rollout/kubectl_rollout_status/?utm_source=openai))

#!/usr/bin/env bash
set -Eeuo pipefail

: "${APP_URL:?Set a runner-reachable application address}"
: "${NAMESPACE:?Set the Kubernetes namespace}"
: "${DEPLOYMENT:?Set the application Deployment name}"
: "${GITHUB_RUN_ID:?Run this example in its GitHub Actions job}"
APP_URL="${APP_URL%/}"

rollback_app() {
  if [[ "${AUTO_ROLLBACK:-false}" == "true" ]]; then
    echo 'Application check failed; attempting approved rollback' >&2
    if kubectl -n "$NAMESPACE" rollout undo "deployment/$DEPLOYMENT" && \
       kubectl -n "$NAMESPACE" rollout status "deployment/$DEPLOYMENT" --timeout=180s; then
      echo 'Rollback rollout completed; attempted release remains failed' >&2
    else
      echo 'Rollback did not complete; operator intervention required' >&2
    fi
  else
    echo 'STOP: application check failed; rollback requires review' >&2
  fi
  exit 1
}

if ! kubectl -n "$NAMESPACE" rollout status "deployment/$DEPLOYMENT" --timeout=180s; then
  echo 'STOP: rollout did not complete; investigate before rollback' >&2
  exit 1
fi

if ! curl -fsS --max-time 8 -o /dev/null "$APP_URL/health"; then
  echo 'FAIL: application health request' >&2
  rollback_app
fi

if ! page=$(curl -fsS --max-time 8 "$APP_URL/"); then
  echo 'FAIL: application smoke request' >&2
  rollback_app
fi
if [[ "$page" != *Catalog* ]]; then
  echo 'FAIL: expected user-facing content is missing' >&2
  rollback_app
fi

# Example contract: a pre-existing sentinel has the plain-text value below.
if ! stored=$(curl -fsS --max-time 8 "$APP_URL/records/release-sentinel"); then
  echo 'STOP: persistence check failed; investigate data before rollback' >&2
  exit 1
fi
if [[ "$stored" != 'release-sentinel-v1' ]]; then
  echo 'STOP: persistence check failed; investigate data before rollback' >&2
  exit 1
fi

# Example contract: PUT stores plain text and GET returns that same text.
record_url="$APP_URL/records/release-gate-$GITHUB_RUN_ID"
if ! curl -fsS --max-time 8 -o /dev/null -X PUT \
  -H 'Content-Type: text/plain' --data-binary "$GITHUB_RUN_ID" "$record_url"; then
  echo 'STOP: persistence check failed; investigate data before rollback' >&2
  exit 1
fi
if ! actual=$(curl -fsS --max-time 8 "$record_url"); then
  echo 'STOP: persistence check failed; investigate data before rollback' >&2
  exit 1
fi
if [[ "$actual" != "$GITHUB_RUN_ID" ]]; then
  echo 'STOP: persistence check failed; investigate data before rollback' >&2
  exit 1
fi

echo 'PASS: rollout, health, smoke, and persistence gates'


Verified course plan date: 2026-10-25