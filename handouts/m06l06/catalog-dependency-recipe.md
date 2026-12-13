# M06L06 — Catalog first deployment (replacement handout)

Read [local Kubernetes setup](../../docs/kubernetes-lab.md). Use only a dedicated
learner cluster, never Studio. This supplements the original scenes' ConfigMap
and Deployment sequence with Catalog's mandatory image, Secret, datastore and
storage dependencies. It is not a transcript or a claim of execution.

## Migration from earlier fixtures

| Older example / assumption | Integrated Catalog choice |
| --- | --- |
| Flaskr SQLite, Node runtime, NGINX replica-lab | root Python image `course-app:local`; Deployment `supplied-app` |
| app + datastore, app-net, datastore-data | Compose app + postgres, default network, pgdata |
| reset proves clean initial state | inspect project ownership; preserve data; seed missing fixtures once |
| browser HTML list at localhost:8080 | JSON Catalog on selected loopback port, container 8080 |
| optional Secret / configuration-only first rollout | required `postgres-auth`, config, persistent datastore, loaded image |
| M09 standalone PostgreSQL Deployment | root `manifests/postgres.yaml` StatefulSet; do not apply both |
| M05 sample app-config/app-secret | root `supplied-app-config` and locally created `postgres-auth` |
| M06 namespace/default NGINX lab | Catalog `app-lab`; don't rename or delete existing unrelated fixtures |

Old attached YAML downloads have explanatory prose and a plan-date footer;
they are reference documents, not raw files for `kubectl apply`. Use the raw
root `manifests/*.yaml` files. Do not merge different fixture label sets, claims,
passwords or namespaces. If the target `app-lab` already contains prior work,
stop and reconcile its owner, controllers, images, Secrets and claims. Do not
apply this over an unknown Deployment or database, and do not delete the old
fixtures to make room. Compose data does not automatically migrate into a PVC:
this recipe initializes a separate synthetic cluster database, not a data copy.

## 1. Confirm prerequisites before applying anything

From repository root, run `python3 -B -m unittest discover -s tests -v`
with the [offline prerequisites](../../docs/local-stack.md#before-docker-defensive-evidence). Review source revision, image
identity and manifest names. On the dedicated learner machine only, build the
root image and load it onto every eligible cluster node. For an already existing
kind cluster `course-lab`, after the M04 image build:

```sh
set -eu
git rev-parse HEAD
docker image inspect course-app:local --format '{{.Id}}'
test "$(kubectl config current-context)" = kind-course-lab
kubectl --context kind-course-lab cluster-info
existing_namespace=$(kubectl --context kind-course-lab get namespace app-lab --ignore-not-found -o name)
test -z "$existing_namespace"
kind load docker-image course-app:local --name course-lab
kubectl --context kind-course-lab get storageclass
```

Stop unless the printed current context is the intended dedicated
`kind-course-lab`; every subsequent command also pins it explicitly. An existing
namespace requires ownership reconciliation before proceeding. A compatible
default dynamic StorageClass with RWO support is required for the claim; if
absent, stop and arrange the learner environment separately. Do not install
provisioners or change cluster policies as part of this handout. `:local` is a
lab build identity; record the actual image ID and source commit, not an invented
registry digest. Reusing this tag later requires deliberate image reload and
rollout handling, not an assumption that unchanged manifests update Pods.

## 2. Namespace → Secret → data → config → application

In the same shell, keep `set -eu` enabled. For a fresh target, prepare the synthetic password file using the M04 recipe
(or a distinct private file for this new cluster); never disclose its contents.

```sh
kubectl --context kind-course-lab apply -f manifests/namespace.yaml
test "$(kubectl --context kind-course-lab get namespace app-lab -o jsonpath='{.status.phase}')" = Active
kubectl --context kind-course-lab -n app-lab create secret generic postgres-auth --from-file=POSTGRES_PASSWORD=.secrets/db-password
kubectl --context kind-course-lab -n app-lab get secret postgres-auth
kubectl --context kind-course-lab apply -f manifests/postgres.yaml
kubectl --context kind-course-lab -n app-lab rollout status statefulset/postgres --timeout=180s
test "$(kubectl --context kind-course-lab -n app-lab get pvc postgres-data -o jsonpath='{.status.phase}')" = Bound
kubectl --context kind-course-lab -n app-lab wait --for=condition=Ready pod/postgres-0 --timeout=30s
kubectl --context kind-course-lab -n app-lab get pod postgres-0
kubectl --context kind-course-lab apply -f manifests/app-config.yaml
kubectl --context kind-course-lab -n app-lab get configmap supplied-app-config
kubectl --context kind-course-lab apply -f manifests/app-deployment.yaml
kubectl --context kind-course-lab -n app-lab rollout status deployment/supplied-app --timeout=180s
```

Require namespace Active, a present Secret (do not print YAML/data), StatefulSet
rollout completion, Bound `postgres-data`, Ready `postgres-0`, and a present
ConfigMap before the app gate. The Secret is **required**, not optional. Create
is first-time only; if it already exists, stop and reconcile rather than replace
it. An existing database does not adopt a new bootstrap password automatically.
The PostgreSQL container uses the same Secret key as the app. Secret mode 0440
and app fsGroup 10001 allow read access without putting values in ConfigMaps.

Stop at a timeout or nonzero exit. StatefulSet health is not application success:
`pg_isready` is not proof of the app's authenticated database read. App startup
creates the table idempotently with a transaction lock; readiness uses the records
table; liveness does not depend on PostgreSQL. Failed readiness must not be
"fixed" by weakening probes or erasing the claim.

## 3. Record the first Deployment accurately

```sh
kubectl --context kind-course-lab -n app-lab get deployment,replicaset,pod,configmap -l app.kubernetes.io/name=supplied-app
kubectl --context kind-course-lab -n app-lab get deployment supplied-app --show-labels
kubectl --context kind-course-lab -n app-lab get pods -l app.kubernetes.io/name=supplied-app --show-labels
kubectl --context kind-course-lab -n app-lab get pods -l app.kubernetes.io/name=supplied-app -o wide
kubectl --context kind-course-lab -n app-lab get deployment supplied-app
kubectl --context kind-course-lab -n app-lab rollout history deployment/supplied-app
kubectl --context kind-course-lab -n default get deployment,pod,configmap -l app.kubernetes.io/name=supplied-app
```

Expected: desired 2, READY 2/2, UP-TO-DATE 2, AVAILABLE 2; matching selector and
Pod labels `app.kubernetes.io/name=supplied-app`. Record the actual revision,
not an assumed `1`. The filtered inventory excludes PostgreSQL and its claim;
keep their explicit checks above. Query named objects if labels look wrong.
No matching default resources is expected for a fresh lab, but an unrelated
pre-existing object must be reconciled, not deleted. All-namespace inventory
from the original scene is optional only if your lab identity has permission;
forbidden cross-namespace listing is not a reason to grant broad access.

This completes the M06 workload gate, not an end-to-end acceptance. For the
next-module route/user-flow check, apply `manifests/app-service.yaml`, seed the
**fresh cluster database** once inside `deploy/supplied-app`, and follow the
in-cluster request and loopback forward in the linked Kubernetes guide. A
completed Deployment rollout alone doesn't prove the Service path, an existing
sentinel, a backup, or a restore.

**Exercise:** rollout is blocked, the claim is Pending, and app Pods wait for
startup. What first? **Solution:** record claim Events and StorageClass state
in the learner lab. Resolve the proven storage prerequisite through that lab's
approved procedure, then repeat datastore and app gates. Do not reseed, change
labels, weaken probes or remove the claim to hide the failure.
