# 6. Milestone 5: Test Connectivity

[Course index](../../../../README.md)

## Learning objective

Prove internal and chosen local routes, one expected failure boundary, and correct Service selection.

## Materials

- [connectivity-lab/workload.yaml](resources/01-connectivity-lab-workload.yaml) — A small, repeatable workload whose labels and application port can be checked against a Service.
- [connectivity-lab/service.yaml](resources/02-connectivity-lab-service.yaml) — The deliberately misdirected Service; change only targetPort to 80 after recording the failed request.
- [connectivity-lab/evidence/connectivity-map.txt](resources/03-connectivity-lab-evidence-connectivity-map.txt) — Record observed routes and results without pre-filling cluster output.

## Supplied Catalog project

Check the real `supplied-app` Service, its EndpointSlices, the loopback path and its separate in-cluster path. See the [project instructions](../../../../docs/kubernetes-lab.md#milestones-45-deploy-and-confirm-the-route).

## Check your understanding

Requests reach the intended Pods, and you have evidence for each port hop.

## Next lesson

Next, decide when a reachable Pod is actually healthy.
