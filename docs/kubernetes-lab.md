# Catalog in a disposable local Kubernetes lab

Start with [Catalog and Compose](local-stack.md). The commands below are learner
instructions, not executed results. Prerequisites: dedicated local cluster with
a default dynamic StorageClass compatible with RWO, kubectl access limited to
the lab, and an app image loaded on **all** eligible nodes. For an existing
kind lab named `course-lab`, `kind load docker-image course-app:local --name
course-lab` loads the image built by Compose; for other local runtimes use the
runtime's supported image-loading procedure. For release exercises use immutable
registry digests from your own synthetic release; `:local` is not a release tag.

## Milestones 4–5: Deploy and confirm the route

Follow the [M06L06 dependency recipe](../handouts/m06l06/catalog-dependency-recipe.md)
and [deployment record](../handouts/m06l06/catalog-deployment-record.md) for the
mandatory sequence: image availability, namespace ownership, Secret, storage
and datastore, ConfigMap, then application rollout. Do not skip a dependency
because the original standalone scene did not require it.

After completing that M06 workload gate on the dedicated learner cluster,
continue to M07's Service and user-flow verification:

```sh
set -eu
kubectl --context kind-course-lab apply -f manifests/app-service.yaml
kubectl --context kind-course-lab -n app-lab get endpointslice -l kubernetes.io/service-name=supplied-app
kubectl --context kind-course-lab -n app-lab exec deploy/supplied-app -- ./bin/seed
kubectl --context kind-course-lab -n app-lab port-forward --address 127.0.0.1 svc/supplied-app 18081:80
```

Do not reseed an existing sentinel when testing recovery. This first seed is for
the separately initialized synthetic cluster database only.

The Secret creation in the dependency recipe is first-time only; do not replace
an existing password casually. The namespace contains two Ready app replicas, one
Ready PostgreSQL replica and a Bound claim when deployment succeeds. The
StatefulSet's governing `postgres-headless` Service is not the app connection
address; app connections go through `postgres` (ClusterIP). `supplied-app` maps
80 → named port `http` → 8080 on matching Ready Pods. In a second terminal:

```sh
curl -fsS http://127.0.0.1:18081/health
curl -fsS http://127.0.0.1:18081/
curl -fsS http://127.0.0.1:18081/records/release-sentinel
```

Expected: `ready`, Catalog JSON with seeded sample, and `release-sentinel-v1`.
Port-forward verifies a local path to a selected Pod, not in-cluster Service
routing. To exercise the actual in-cluster route without publishing a port,
run a read from the existing app container:

```sh
kubectl --context kind-course-lab -n app-lab exec deploy/supplied-app -- python -c "import urllib.request; print(urllib.request.urlopen('http://supplied-app/health', timeout=5).read().decode())"
```

Stop the port-forward with Ctrl+C. If the claim is Pending, inspect the StorageClass
and Events; don't delete the claim. If there is no Ready endpoint, compare Service
selector to Pod labels, then check Pod readiness and resource events. If Pods
show `ImagePullBackOff`, confirm artifact identity and image availability on the
assigned nodes; don't change the tag blindly.

## Milestones 6–7: distinguish availability and data

| App state | `/health/startup` | `/health/ready` and `/health` | `/health/live` |
| --- | --- | --- | --- |
| Schema not initialized, handler listening | 503 | 503 | 200 |
| Available | 200 | 200 | 200 |
| Datastore becomes unavailable after startup | 200 | 503 or timeout | 200 |
| Process draining while handler still answers | 200 if previously initialized | 503 | 200 |

A failed readiness probe should remove an endpoint from normal routing, not
restart that container. Check the app Pod directly to compare its health paths
if the Service has no Ready endpoints. A bounded database check reads the
records table; success does not prove writes. The user-path gate must still
verify a PUT and GET. Graceful shutdown stops accepting new work and waits for
in-flight handler threads, subject to Kubernetes' termination deadline. This
does not guarantee zero dropped requests. For a dedicated availability fault
exercise use the separate M08 fixture, not the saved main project data.

Before an authorized learner-only data Pod replacement, record `postgres-0` UID,
claim name/status, and sentinel readback; prepare and verify a logical backup
using the M09 backup lesson in a separate restore target. Afterwards compare a
new Pod UID, the same Bound claim, application readiness and the unchanged
sentinel bytes without reseeding. A restart/readback is not a restore test.

## Exercise and solution: follow the evidence (M12–14)

1. Given a Ready app Pod but no Ready endpoints, compare the Service selector,
   EndpointSlices and `metadata.labels` on the Pod. What should be fixed?
2. Given a new revision where the app starts and responds to `/health/live` but
   the sentinel is wrong, should the release pass? Should you automatically
   roll back the database?

**Solution:** For (1), if selector drift is confirmed, restore
`app.kubernetes.io/name: supplied-app` in the Service manifest. In the learner
cluster, reapply only that Service after reviewing the diff; verify an EndpointSlice
has a Ready target and repeat the in-cluster request. If selectors already match,
look at target readiness and named ports rather than changing selectors. For (2),
fail the gate and investigate the data path first; no automatic database rollback.
Record the previously verified image digest, its revision and the failing check.
An approved app-only rollback needs rollout, health, PUT/GET and old-sentinel
verification plus updated desired state. Record what was actually observed;
these checks do not establish a hosted CI deployment, restore or production readiness.
