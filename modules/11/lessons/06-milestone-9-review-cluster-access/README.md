# 6. Milestone 9: Review Cluster Access

[Course index](../../../../README.md)

## Learning objective

Inspect manifests and live access, remove excess permissions and document allowed and denied results.

## Materials

- [access-review.yaml](resources/01-access-review.yaml) — Lab-scoped identity and access manifest. Apply this version for the before tests; then remove "secrets" from the Role resources and reapply for the after tests.
- [review-client.yaml](resources/02-review-client.yaml) — A small lab Deployment that identifies the reviewed ServiceAccount and references, but does not print, the lab Secret.
- [access-review-commands.txt](resources/03-access-review-commands.txt) — Bash-compatible command sequence for a local lab cluster. Run each section in order and stop if a creation, update, comparison, or rollout fails.
- [Access-review reference notes](resources/04-Access-review-reference-notes.txt) — Source-grounded checks to use when interpreting the saved lab evidence.

## Check your understanding

Your access decision is backed by permission tests and a redacted Secret-rotation record.

## Next lesson

Next, begin troubleshooting from what a user actually experienced.
