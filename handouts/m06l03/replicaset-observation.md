# M06L03 — Replacement versus a new Pod template

## Setup and input

Read the raw [web-deployment.yaml](web-deployment.yaml) in a text editor or
parse it locally with Python 3/PyYAML (see
[offline setup](../../docs/local-stack.md#before-docker-defensive-evidence)).
No running Pods are needed to complete the worksheet. Do not apply the old
prose-wrapped download. This is the narrated **standalone** NGINX fixture:
`default/replica-lab`, two replicas, selector `app=replica-lab`, container
`web`, `nginx:1.30.6-alpine`, port 80. A container port does not publish a port.
It is not Catalog's `app-lab/supplied-app` or its namespaced labels and data stack.

```sh
python3 -B -c 'import yaml; from pathlib import Path; x=yaml.safe_load(Path("handouts/m06l03/web-deployment.yaml").read_text()); s=x["spec"]; print(x["metadata"]["name"], s["replicas"], s["selector"]["matchLabels"] == s["template"]["metadata"]["labels"])'
```

Expected: `replica-lab 2 True`. This verifies the exercise input, not the
existence or readiness of any controller objects.

## Exercise and solution

Draw Deployment → ReplicaSet → Pods. Predict what changes in each observation:

| Observation prompt | Expected after convergence (worked solution) |
| --- | --- |
| Initial applied template | Deployment `2/2` Ready, active ReplicaSet desired 2 and ready 2, two Ready Pods belonging to it. Generated names are observations, not inputs. |
| One container restarts | Same Pod UID; a restart count may increase. Not proof of Pod replacement or a new ReplicaSet. |
| A Pod is lost; template unchanged | A different Pod UID fills the gap; the same ReplicaSet remains responsible and converges back to two. |
| Only the template image changes to narrated `nginx:1.31.8-alpine` | In a fresh successful rollout, a new ReplicaSet adopts the new template, scales to 2, old ReplicaSet scales to 0. The old controller can remain visible. |

Label queries establish membership clues; owner references establish actual
ownership. A count during rollout is transient: terminating/starting Pods can
coexist. Two Pod names or a new ReplicaSet alone do not prove rollout success.
The image tags are narration inputs, not a registry availability assertion.
If comparing to an independently observed learner-cluster run, preserve the
actual image error or timeout instead of treating expected values as measured.
No Pod removal, cluster commands or remote images are needed for this worksheet.
