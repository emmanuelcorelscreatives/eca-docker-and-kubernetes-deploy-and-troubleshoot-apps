# 5. Observe Probe Failures

[Course index](../../../../README.md)

## Learning objective

Use Events and Pod status to distinguish application failure from probe misconfiguration.

## Materials

- [probe-observe.yaml](resources/01-probe-observe.yaml) — Reproduce one readiness-probe port mismatch in an isolated namespace.
- [Probe observation commands](resources/02-Probe-observation-commands.txt) — Capture the failure before changing the readiness port, test the application directly, and verify the correction.

## Check your understanding

You can interpret probe failure evidence before changing the workload.

## Next lesson

Next, test the application's full availability behavior.
