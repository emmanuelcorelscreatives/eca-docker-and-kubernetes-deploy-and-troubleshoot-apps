# 2. PersistentVolume and PersistentVolumeClaim

[Course index](../../../../README.md)

## Learning objective

Bind a PersistentVolumeClaim, inspect its lifecycle and connect it to the intended mount.

## Materials

- [claim.yaml](resources/01-claim.yaml) — Apply the lab storage request in the storage-lab namespace.
- [consumer.yaml](resources/02-consumer.yaml) — Create a temporary Pod whose storage reference can be inspected without modifying the supplied application.
- [Storage binding quick check](resources/03-Storage-binding-quick-check.txt) — Repeat the demonstration and record the actual claim-to-volume connection.

## Check your understanding

You can trace the workload's storage request to a bound claim.

## Next lesson

Next, confirm the claim is mounted where the app writes.
