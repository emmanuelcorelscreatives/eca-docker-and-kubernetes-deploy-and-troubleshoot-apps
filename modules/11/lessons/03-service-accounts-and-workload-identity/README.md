# 3. Service Accounts and Workload Identity

[Course index](../../../../README.md)

## Learning objective

Explain the identity used by a Pod and remove unnecessary API access.

## Materials

- [identity-demo-initial.yaml](resources/01-identity-demo-initial.yaml) — Initial Deployment for observing the namespace default ServiceAccount and automatic token mounting.
- [identity-demo-sa.yaml](resources/02-identity-demo-sa.yaml) — Dedicated, namespaced workload identity to apply before updating the Deployment.
- [identity-demo-final.yaml](resources/03-identity-demo-final.yaml) — Final Deployment with an explicit ServiceAccount and automatic API credential mounting disabled.
- [workload-identity-commands](resources/04-workload-identity-commands.txt) — Run the comparison and verify the live Pod identity without revealing a token.

## Check your understanding

The workload has an explicit identity and no assumed need for API access.

## Next lesson

Next, grant one diagnostic action and deny another.
