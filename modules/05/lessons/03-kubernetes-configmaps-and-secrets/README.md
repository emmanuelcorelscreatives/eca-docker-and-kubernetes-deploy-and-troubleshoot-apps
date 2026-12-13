# 3. Kubernetes ConfigMaps and Secrets

[Course index](../../../../README.md)

## Learning objective

Translate non-sensitive settings and credentials into Kubernetes-native resources.

## Current student inputs and worksheet

- [Standalone raw ConfigMap](../../../../handouts/m05l03/app-config.yaml)
- [Secret shape (reading only)](../../../../handouts/m05l03/secret-shape.md)
- [Configuration exercise and Catalog mapping](../../../../handouts/m05l03/config-and-secret-lab.md)

Complete the worksheet offline. Do not mix the standalone fixture with Catalog.

## Preserved narration-era downloads

These files retain the original examples and commands. The YAML downloads
include prose and are not raw apply inputs. Use the current worksheet above;
it does not require the original live commands.

- [app-config.yaml](resources/01-app-config.yaml) — Example non-sensitive Kubernetes configuration to adapt to the application.
- [app-secret.example.yaml](resources/02-app-secret.example.yaml) — Credential-resource shape with a non-credential placeholder; do not apply unchanged.
- [configuration-resource-lab](resources/03-configuration-resource-lab.txt) — Reproduce creation and value-safe inspection in a bash lab terminal.

## Supplied Catalog project

Trace the root Catalog ConfigMap and Secret references in the worksheet. The example Secret is not a credential to deploy. See the [project instructions](../../../../docs/kubernetes-lab.md#milestones-45-deploy-and-confirm-the-route).

## Check your understanding

Your Kubernetes configuration separates ordinary values from credentials.

## Next lesson

Next, choose how the application receives those values.
