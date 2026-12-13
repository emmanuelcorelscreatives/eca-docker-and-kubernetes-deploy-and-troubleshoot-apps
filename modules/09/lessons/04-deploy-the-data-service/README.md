# 4. Deploy the Data Service

[Course index](../../../../README.md)

## Learning objective

Run the datastore or file service with project-appropriate configuration, storage and health behavior.

## Materials

- [k8s/postgres.yaml](resources/01-k8s-postgres.yaml) — Runnable single-replica PostgreSQL Deployment and internal Service for an existing claim and Secret.
- [k8s/db-client.yaml](resources/02-k8s-db-client.yaml) — Temporary in-cluster PostgreSQL client that reads the existing credential without embedding it.
- [Data-service lab commands](resources/03-Data-service-lab-commands.txt) — Run the checks and connection test in a Bash terminal; create the Secret only if it does not already exist.
- [Application connection check](resources/04-Application-connection-check.txt) — Map the supplied application's existing database settings to the running lab service without assuming its configuration keys.
- [Technical references](resources/05-Technical-references.txt) — Grounding for the image data path, probe behavior, Service routing, Deployment strategy, and connection test.

## Supplied Catalog project

Use the root StatefulSet, claim and Service for Catalog. The older PostgreSQL Deployment resource is a separate example; do not apply both. See the [project instructions](../../../../docs/kubernetes-lab.md#milestones-45-deploy-and-confirm-the-route).

## Check your understanding

The application can use a data service backed by persistent storage.

## Next lesson

Next, create a backup and define what it can recover.
