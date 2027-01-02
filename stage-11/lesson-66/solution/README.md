# Lesson 66 solution

1. `helm history catalog -n drill66-lab` shows revision 2 failed. The new Pod uses image catalog-api:9.9.9 and is ImagePullBackOff. `helm rollback catalog 1 -n drill66-lab` returns the release to the deployed revision and records that rollback as a new revision.
2. `kubectl get deploy dev-catalog -n drill66-lab` is 0/1 available. The patch named catalog-api-typo, so Kustomize added a second container instead of changing catalog-api. Copy `solution/fixed-patch.yaml` over `overlays/dev/bad-patch.yaml`, then apply the dev overlay again. The fixed patch names catalog-api and sets image catalog-api:3.2.0.
3. `kubectl get crd drillitems.academy.example` has a deletionTimestamp. DrillItem catalog-item still has finalizer academy.example/hold. Remove that finalizer so the custom resource can be deleted and the CRD can finish terminating.
