# Stage 10, Lesson 53 — Requests, Limits and QoS: OOMKilled, CPU Throttling and Pod-Level Resources

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 10 — Storage, Scheduling, Quotas, Scaling and Rollbacks (2027)  
**Tools verified:** kubectl, kind cluster `fluency`, Kubernetes v1.37.0, catalog-api:3.2.0

## What You Practice in This Lesson

1. **Guaranteed:** `qos-guaranteed` sets equal CPU and memory requests and limits.
2. **Burstable:** `qos-burstable` sets requests lower than limits.
3. **BestEffort:** `qos-besteffort` sets no requests and no limits.
4. **OOMKilled:** `oom-demo` crosses its 64Mi memory limit and ends with exit code 137.
5. **CPU throttling:** `cpu-throttle` has a 100m CPU limit, and `cpu.stat` shows throttled periods.
6. **Pod-level resources:** `pod-level` sets one budget on the Pod for containers `api` and `worker`, and the class is Burstable.
7. **Pending:** `too-large` requests 32Gi and stays Pending with `Insufficient memory`.
8. **Invalid limit:** a memory limit below the request is rejected by the API.

## Setup

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-10/lesson-53
```

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 53 cheat sheet](Lesson_53_Cheat_Sheet.pdf).
