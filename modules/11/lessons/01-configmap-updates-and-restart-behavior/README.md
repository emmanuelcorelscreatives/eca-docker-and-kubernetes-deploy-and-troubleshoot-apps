# 1. ConfigMap Updates and Restart Behavior

[Course index](../../../../README.md)

## Learning objective

Change ordinary configuration and verify whether the app rereads it or needs a restart.

## Materials

- [config-refresh.yaml](resources/01-config-refresh.yaml) — Runnable, non-sensitive ConfigMap and Deployment for comparing a mounted-file update with an environment value read at startup.
- [Configuration update verification record](resources/02-Configuration-update-verification-record.txt) — Capture evidence for this experiment and repeat the same check for an ordinary setting in the course application.

## Check your understanding

You have tested, rather than assumed, how the app receives a changed setting.

## Next lesson

Next, verify a Secret reference without revealing its value.
