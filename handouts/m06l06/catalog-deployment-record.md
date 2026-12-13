# M06L06 — Catalog first-deployment record (replacement handout)

Follow [dependency order](catalog-dependency-recipe.md). This replaces the
configuration-only original record for integrated Catalog; no success is prefilled.

Source commit: ______  Actual local image ID: ______
Dedicated context: ______  namespace owner/fresh-state decision: ______
Image loaded on eligible nodes: ______  learner-machine date/tools: ______
Credential origin/matching decision (never its value): ______

| Gate | Required expectation | Actual PASS / FAIL / NOT RUN and evidence |
| --- | --- | --- |
| Offline | unit/config relationship checks pass; not API validation | ______ |
| Namespace | `app-lab` Active, explicit dedicated context | ______ |
| Secret | `postgres-auth` exists, POSTGRES_PASSWORD reference reviewed | ______ |
| Storage | default compatible provisioner; `postgres-data` Bound | ______ |
| Datastore | StatefulSet postgres rollout completes; postgres-0 Ready | ______ |
| Config | supplied-app-config present with correct host/file references | ______ |
| App rollout | supplied-app; desired=2, ready=2, updated=2, available=2 | ______ |
| Ownership | selector equals matching Pod-template labels; actual RS/Pods recorded | ______ |
| Image | declared course-app:local; actual image identity matches loaded build | ______ |
| History | actual reported revision, no assumed first revision | ______ |
| Location | app-lab; default-name/label check; conflicts reconciled | ______ |

ReplicaSet and actual Pod names / restart counts: ______
Failed command, sanitized observation, narrow correction and repeated result: ______

Next-module evidence, separately marked: Service applied ______; Ready
EndpointSlice ______; initial seed ______; in-cluster user request ______;
loopback user request ______; sentinel readback ______.

A rollout-only pass is not a user-path pass. Storage replacement, logical
restore, hosted CI, immutable registry release and public delivery are separate
NOT RUN checks unless actually measured. Keep credentials out of all records.
