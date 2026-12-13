# M06L04 — Selector fit is not selector mutability

## Setup and input

Open [selector-lab.yaml](selector-lab.yaml) in the repository. It is the
narrated standalone one-replica `selector-lab` workload; the narrator targets a
separate `selector-lab` namespace. The YAML leaves namespace selection to the
caller. It is not `default/replica-lab` or the Catalog Deployment. Read the file
without applying it. If using the check below, use Python 3/PyYAML as described in
[offline setup](../../docs/local-stack.md#before-docker-defensive-evidence).

```sh
python3 -B -c 'import yaml; from pathlib import Path; s=yaml.safe_load(Path("handouts/m06l04/selector-lab.yaml").read_text())["spec"]; labels=s["template"]["metadata"]["labels"]; print(all(labels.get(k) == v for k,v in s["selector"]["matchLabels"].items()))'
```

Expected: `True` for these two exact `matchLabels` pairs. This is not a general
selector engine or admission check. Work on paper or on a scratch copy; retain
the supplied input. No cluster, namespace creation or cleanup is needed.

## Exercise and worked solution

| Change or observation | Local analysis | API behavior discussed in the narration (not tested here) |
| --- | --- | --- |
| Baseline: `app=selector-lab,component=web`; template also has `track=stable` | Both required pairs match. Extra template label allowed. Deployment metadata labels are separate. | Matching label query can list the Pod once it exists, even if it is not Ready; generated `pod-template-hash` is an extra label. |
| Change **only** template `component` to `worker` in the mismatch copy | `False`: the required `component=web` is absent. | A server-side dry-run create should reject the selector/template mismatch. A connection or authorization error is not this result. |
| Add `track=stable` to an **existing Deployment's selector** | Candidate still matches template; selector differs from original. | A server-side dry-run update should reject the changed immutable `spec.selector` even though labels match. |
| Keep selector unchanged and change only template `track` to `canary` | `True`, original selector unchanged. | Not rejected for selector mismatch or immutability; an accepted template change would roll out, subject to other admission rules. |

Two pairs are an AND, not alternatives. Adding `component=web` distinguishes
`worker` Pods with the same app label. Avoid overlapping controller selectors;
labels expected to change, like `track`, should not define identity here. If
identity must change, plan a separate migration rather than treating it as an
in-place patch. Do not delete a namespace or workload to pass this exercise.
A server dry run still contacts a cluster; no API call is part of this handout's
offline verification.
