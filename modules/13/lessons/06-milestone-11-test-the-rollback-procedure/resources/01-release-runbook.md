Docker and Kubernetes: Deploy and Troubleshoot Apps — Lesson 6: Milestone 11: Test the Rollback Procedure
Resource: release-runbook.md
Purpose: Reusable record and execution procedure for the lab rollback drill.

# Rollback procedure and drill record

Fill in every value from the lab. Do not put credentials in this file.

## Release identity
- Cluster context:
- Namespace (`NS`):
- Deployment (`DEPLOY`):
- Application container (`CONTAINER`):
- Working health URL (`HEALTH_URL`):
- Working user-route URL (`SMOKE_URL`):
- Known-good revision (`GOOD_REV`) and verified image:
- Bad revision and drill image:
- Recovered revision and verified image:

## Preconditions
- Confirm this is the intended lab context: `kubectl config current-context`
- Record ready/desired replicas and update strategy: `kubectl get deployment "$DEPLOY" -n "$NS" -o yaml`
- Confirm baseline rollout: `kubectl rollout status deployment/"$DEPLOY" -n "$NS" --timeout=180s`
- Confirm baseline routes: `curl -fsS -o /dev/null "$HEALTH_URL"` and `curl -fsS -o /dev/null "$SMOKE_URL"`
- Record the baseline read-only user action and its observed result:
- Confirm the chosen revision: `kubectl rollout history deployment/"$DEPLOY" -n "$NS" --revision="$GOOD_REV"`

## Failing release evidence
- Image-change time, UTC:
- First failing signal time, UTC:
- New Pod name and actual failing status/Event:
- Was the established user route reachable during the failed rollout? Record the observed check:

## Rollback commands
Run these in the lab shell with the recorded variables set:

```sh
START_EPOCH=$(date +%s)
date -u '+%Y-%m-%dT%H:%M:%SZ'
kubectl rollout undo deployment/"$DEPLOY" -n "$NS" --to-revision="$GOOD_REV"
kubectl rollout status deployment/"$DEPLOY" -n "$NS" --timeout=180s
kubectl get deployment "$DEPLOY" -n "$NS" -o wide
curl -fsS -o /dev/null "$HEALTH_URL"
curl -fsS -o /dev/null "$SMOKE_URL"
```

Repeat the recorded read-only user action. If any check fails, record the failure and investigate; do not declare recovery. Once all checks pass:

```sh
END_EPOCH=$(date +%s)
printf 'Rollback decision to verified recovery: %s seconds\n' "$((END_EPOCH-START_EPOCH))"
```

If `BAD_SIGNAL_EPOCH` was set at the first failing signal:

```sh
printf 'First failing signal to verified recovery: %s seconds\n' "$((END_EPOCH-BAD_SIGNAL_EPOCH))"
```

## Recovery evidence
- Rollback initiation time, UTC:
- All checks passed time, UTC:
- Decision-to-verified-recovery seconds:
- First-signal-to-verified-recovery seconds, if measured:
- Ready/desired replicas and verified image:
- Health request result:
- User-route request result:
- Read-only user-action result:
- Observed service interruption, if any; keep distinct from rollback duration:
- Command, lookup, or decision that slowed recovery:

## Before the next release
- Compare the release manifest's image with the verified live image. Correct the planned release configuration before reapplying it.
- Retain the recorded failing signal, revision history, timings, and checks with this runbook.

Verified course plan date: 2026-10-25