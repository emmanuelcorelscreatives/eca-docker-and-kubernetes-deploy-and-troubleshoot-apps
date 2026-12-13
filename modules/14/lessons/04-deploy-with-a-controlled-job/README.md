# 4. Deploy with a Controlled Job

[Course index](../../../../README.md)

## Learning objective

Apply manifests or a templated release from automation while keeping configuration reviewable.

## Materials

- [Staging deployment job](resources/01-Staging-deployment-job.txt) — Copyable GitHub Actions workflow for applying the reviewed staging overlay.
- [Staging overlay template](resources/02-Staging-overlay-template.txt) — Keep the deployment namespace and promoted image digest in a reviewable file.
- [Deployment review checklist](resources/03-Deployment-review-checklist.txt) — Record the configuration and job settings to inspect before a staging deployment.

## Supplied Catalog project

The staging downloads are illustrative templates, not enabled workflows; keep app identity and credentials under review. See the [project instructions](../../../../docs/release-evidence.md#gate-order-and-expected-results).

## Check your understanding

Deployment can run from a documented job rather than hidden local commands.

## Next lesson

Next, decide when that job should pass or trigger recovery.
