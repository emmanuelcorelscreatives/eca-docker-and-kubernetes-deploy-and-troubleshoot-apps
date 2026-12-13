# 1. Health Endpoint Design

[Course index](../../../../README.md)

## Learning objective

Choose liveness, readiness and startup signals that reflect the application's real dependencies.

## Materials

- [health-contract.txt](resources/01-health-contract.txt) — Working example and fill-in contract for choosing application-specific health signals.

## Supplied Catalog project

Compare Catalog’s startup, readiness and liveness contract; `/health` aliases readiness. See the [project instructions](../../../../docs/kubernetes-lab.md#milestones-67-distinguish-availability-and-data).

## Check your understanding

Each health signal has a distinct question to answer.

## Next lesson

Next, connect those signals to Kubernetes probes.
