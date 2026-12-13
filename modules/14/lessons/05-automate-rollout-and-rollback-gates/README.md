# 5. Automate Rollout and Rollback Gates

[Course index](../../../../README.md)

## Learning objective

Make health, smoke and persistence checks explicit release gates and define the response to failure.

## Materials

- [release/gate.sh](resources/01-release-gate.sh) — Example gate for an application-only release; adapt the illustrative HTTP routes, response, sentinel, and rollback policy before use. The bounded rollout, undo, and request-failure behavior follow the relevant command references. ([kubernetes.io](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_rollout/kubectl_rollout_status/?utm_source=openai))
- [GitHub Actions gate insertion](resources/02-GitHub-Actions-gate-insertion.txt) — Place these fields in the existing deployment job, after its checkout, cluster-access, and apply steps. Bash step failures fail the job; concurrency limits overlapping active deployment jobs. ([docs.github.com](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax?utm_source=openai))
- [Release-gate decision record](resources/03-Release-gate-decision-record.txt) — Record the intended response before enabling the gate; a stalled Deployment reports failure rather than automatically reverting, and undo changes the Deployment rollout rather than repairing stored data. ([kubernetes.io](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/?source=post_page-----129a75b79d58--------------------------------&utm_source=openai))

## Check your understanding

The release path has explicit signals for success and failure.

## Next lesson

Next, complete the deployment and hand another operator the evidence.
