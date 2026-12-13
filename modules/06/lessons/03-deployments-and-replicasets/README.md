# 3. Deployments and ReplicaSets

[Course index](../../../../README.md)

## Learning objective

Use a Deployment to declare replicas and observe Kubernetes replacing unhealthy or changed Pods.

## Current student inputs and worksheet

- [Standalone narrated NGINX fixture](../../../../handouts/m06l03/web-deployment.yaml)
- [ReplicaSet observation exercise](../../../../handouts/m06l03/replicaset-observation.md)

Complete the worksheet offline. Do not mix the standalone fixture with Catalog.

## Preserved narration-era downloads

These files retain the original examples and commands. The YAML downloads
include prose and are not raw apply inputs. Use the current worksheet above;
it does not require the original live commands.

- [web-deployment.yaml](resources/01-web-deployment.yaml) — Starting Deployment manifest for the two-replica exercise.
- [Deployment observation commands](resources/02-Deployment-observation-commands.txt) — Repeat the observation and replacement steps without guessing generated Pod names.

## Check your understanding

You can connect the Deployment's desired replicas to its running Pods.

## Next lesson

Next, make sure the controller selects the right Pods.
