# 6. Milestone 6: Prove Availability Behavior

[Course index](../../../../README.md)

## Learning objective

Test slow startup and a broken health path, then restore accepted readiness, restart and shutdown behavior.

## Materials

- [milestone6.yaml](resources/01-milestone6.yaml) — Reproducible single-replica availability test application, Service, and in-cluster request Pod.
- [milestone6-commands](resources/02-milestone6-commands.txt) — Commands for each fault, restoration, request check, and evidence capture.
- [milestone6-evidence](resources/03-milestone6-evidence.txt) — Record observed behavior without substituting expected values for actual results.

## Supplied Catalog project

Compare the Catalog health paths. The availability fixture is a standalone fault exercise. See the [project instructions](../../../../docs/kubernetes-lab.md#milestones-67-distinguish-availability-and-data).

## Check your understanding

You have observed when traffic is allowed, when restarts occur and how recovery looks.

## Next lesson

Next, protect data when a Pod is replaced.
