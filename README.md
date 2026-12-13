# Docker and Kubernetes: Deploy and Troubleshoot Apps

Emmanuel Corels Academy

Designed for developers and junior infrastructure professionals with basic Linux knowledge, this beginner-to-intermediate course follows one application through every deployment stage. You will package it with Docker, run it locally with Compose, move it to Kubernetes, and learn how to tell whether it is healthy—not merely running. Practical milestones leave you with manifests, test results, troubleshooting notes and a release runbook. In the final project, you will deploy the application with persistent data, prove its health and recovery behavior, and hand another operator the evidence needed to repeat the release.

## Using these materials

Work through the modules in order. Each lesson page identifies its objective and supplied resources. Read setup instructions in each resource before running commands; examples can be lesson-specific rather than parts of one runnable application. Use an isolated practice environment and synthetic data, not production credentials or systems. Cloud and hosted-service exercises may incur charges; review prerequisites and cleanup instructions first.

Expected results in exercises are expectations, not a claim that a test was executed on your machine. Retain your observations and compare them with the stated checks.

## Start the supplied Catalog project

- [Application map, offline tests, Docker and Compose](docs/local-stack.md)
- [Local Kubernetes deployment, health and troubleshooting](docs/kubernetes-lab.md)
- [Release and handover exercise](docs/release-evidence.md)

Use these linked paths for the main project. Existing lesson downloads retain
standalone examples (such as Flaskr, Node, NGINX and the standalone probe lab),
which are not interchangeable with the Catalog files. Use the supplied project
runbooks in place of any older example that resets storage or assumes different
names or ports. Do not copy hosted staging templates into a live pipeline.

## Curriculum

### 1. Welcome and the Deployment Path

- [1. Course Introduction and Landing-Page Video](modules/01/lessons/01-course-introduction-and-landing-page-video/README.md)
- [2. Meet the Supplied Application](modules/01/lessons/02-meet-the-supplied-application/README.md)
- [3. Containers and Clusters in Plain Language](modules/01/lessons/03-containers-and-clusters-in-plain-language/README.md)
- [4. Prepare the Lab and Toolchain](modules/01/lessons/04-prepare-the-lab-and-toolchain/README.md)
- [5. Define Operational Success](modules/01/lessons/05-define-operational-success/README.md)
- [6. Create the Project Inventory](modules/01/lessons/06-create-the-project-inventory/README.md)

### 2. Docker Images and Secure Builds

- [1. Read and Write a Dockerfile](modules/02/lessons/01-read-and-write-a-dockerfile/README.md)
- [2. Build Context and .dockerignore](modules/02/lessons/02-build-context-and-dockerignore/README.md)
- [3. Layers, Cache and Rebuilds](modules/02/lessons/03-layers-cache-and-rebuilds/README.md)
- [4. Pin and Scan Base Images](modules/02/lessons/04-pin-and-scan-base-images/README.md)
- [5. Run as a Non-Root User](modules/02/lessons/05-run-as-a-non-root-user/README.md)
- [6. Milestone 1: Build the First Image](modules/02/lessons/06-milestone-1-build-the-first-image/README.md)

### 3. Containers, Ports, Volumes and Networks

- [1. Container Lifecycle and Naming](modules/03/lessons/01-container-lifecycle-and-naming/README.md)
- [2. Port Publishing and Reachability](modules/03/lessons/02-port-publishing-and-reachability/README.md)
- [3. Environment Configuration](modules/03/lessons/03-environment-configuration/README.md)
- [4. Bind Mounts and Named Volumes](modules/03/lessons/04-bind-mounts-and-named-volumes/README.md)
- [5. Container Networks and DNS](modules/03/lessons/05-container-networks-and-dns/README.md)
- [6. Debug a Broken Container](modules/03/lessons/06-debug-a-broken-container/README.md)

### 4. Docker Compose for Local Multi-Container Development

- [1. Compose YAML and Service Definitions](modules/04/lessons/01-compose-yaml-and-service-definitions/README.md)
- [2. Dependency Startup and Readiness](modules/04/lessons/02-dependency-startup-and-readiness/README.md)
- [3. Compose Configuration and Overrides](modules/04/lessons/03-compose-configuration-and-overrides/README.md)
- [4. Persistent Development Data](modules/04/lessons/04-persistent-development-data/README.md)
- [5. Logs and One-Off Commands](modules/04/lessons/05-logs-and-one-off-commands/README.md)
- [6. Milestone 2: Run the Local Stack](modules/04/lessons/06-milestone-2-run-the-local-stack/README.md)

### 5. Configuration and Secrets

- [1. Configuration Categories](modules/05/lessons/01-configuration-categories/README.md)
- [2. Compose Environment Files](modules/05/lessons/02-compose-environment-files/README.md)
- [3. Kubernetes ConfigMaps and Secrets](modules/05/lessons/03-kubernetes-configmaps-and-secrets/README.md)
- [4. Mount Versus Environment Injection](modules/05/lessons/04-mount-versus-environment-injection/README.md)
- [5. Rotate a Local Credential](modules/05/lessons/05-rotate-a-local-credential/README.md)
- [6. Milestone 3: Prove Secret Separation](modules/05/lessons/06-milestone-3-prove-secret-separation/README.md)

### 6. Kubernetes Objects and Deployments

- [1. Namespaces and Labels](modules/06/lessons/01-namespaces-and-labels/README.md)
- [2. Pods and Containers](modules/06/lessons/02-pods-and-containers/README.md)
- [3. Deployments and ReplicaSets](modules/06/lessons/03-deployments-and-replicasets/README.md)
- [4. Selectors and Immutable Identity](modules/06/lessons/04-selectors-and-immutable-identity/README.md)
- [5. Apply, Inspect and Diff](modules/06/lessons/05-apply-inspect-and-diff/README.md)
- [6. Milestone 4: Deploy the App](modules/06/lessons/06-milestone-4-deploy-the-app/README.md)

### 7. Services and Application Connectivity

- [1. ClusterIP and Service Discovery](modules/07/lessons/01-clusterip-and-service-discovery/README.md)
- [2. NodePort and Local Access](modules/07/lessons/02-nodeport-and-local-access/README.md)
- [3. LoadBalancer and Ingress Concepts](modules/07/lessons/03-loadbalancer-and-ingress-concepts/README.md)
- [4. Port, TargetPort and Protocol Checks](modules/07/lessons/04-port-targetport-and-protocol-checks/README.md)
- [5. Network Policies as an Extension](modules/07/lessons/05-network-policies-as-an-extension/README.md)
- [6. Milestone 5: Test Connectivity](modules/07/lessons/06-milestone-5-test-connectivity/README.md)

### 8. Health Checks and Graceful Startup

- [1. Health Endpoint Design](modules/08/lessons/01-health-endpoint-design/README.md)
- [2. Startup, Readiness and Liveness](modules/08/lessons/02-startup-readiness-and-liveness/README.md)
- [3. Initial Delays and Timeouts](modules/08/lessons/03-initial-delays-and-timeouts/README.md)
- [4. Graceful Shutdown and Signals](modules/08/lessons/04-graceful-shutdown-and-signals/README.md)
- [5. Observe Probe Failures](modules/08/lessons/05-observe-probe-failures/README.md)
- [6. Milestone 6: Prove Availability Behavior](modules/08/lessons/06-milestone-6-prove-availability-behavior/README.md)

### 9. Persistent Storage and Stateful Dependencies

- [1. Ephemeral Storage and Data Loss](modules/09/lessons/01-ephemeral-storage-and-data-loss/README.md)
- [2. PersistentVolume and PersistentVolumeClaim](modules/09/lessons/02-persistentvolume-and-persistentvolumeclaim/README.md)
- [3. Access Modes and Mount Paths](modules/09/lessons/03-access-modes-and-mount-paths/README.md)
- [4. Deploy the Data Service](modules/09/lessons/04-deploy-the-data-service/README.md)
- [5. Backups and Restore Boundaries](modules/09/lessons/05-backups-and-restore-boundaries/README.md)
- [6. Milestone 7: Replace the Data Pod](modules/09/lessons/06-milestone-7-replace-the-data-pod/README.md)

### 10. Resources, Scheduling and Scaling

- [1. Requests and Limits](modules/10/lessons/01-requests-and-limits/README.md)
- [2. Resource Failures and OOM Symptoms](modules/10/lessons/02-resource-failures-and-oom-symptoms/README.md)
- [3. Horizontal Scaling Concepts](modules/10/lessons/03-horizontal-scaling-concepts/README.md)
- [4. Rolling Update Strategy](modules/10/lessons/04-rolling-update-strategy/README.md)
- [5. Disruption and Availability](modules/10/lessons/05-disruption-and-availability/README.md)
- [6. Milestone 8: Exercise Scale and Pressure](modules/10/lessons/06-milestone-8-exercise-scale-and-pressure/README.md)

### 11. Kubernetes Access and Runtime Configuration

- [1. ConfigMap Updates and Restart Behavior](modules/11/lessons/01-configmap-updates-and-restart-behavior/README.md)
- [2. Secret References and Permissions](modules/11/lessons/02-secret-references-and-permissions/README.md)
- [3. Service Accounts and Workload Identity](modules/11/lessons/03-service-accounts-and-workload-identity/README.md)
- [4. RBAC Roles and RoleBindings](modules/11/lessons/04-rbac-roles-and-rolebindings/README.md)
- [5. Namespace Boundaries and Admission](modules/11/lessons/05-namespace-boundaries-and-admission/README.md)
- [6. Milestone 9: Review Cluster Access](modules/11/lessons/06-milestone-9-review-cluster-access/README.md)

### 12. Logs, Events and Systematic Troubleshooting

- [1. Start with the User Symptom](modules/12/lessons/01-start-with-the-user-symptom/README.md)
- [2. Check Workload and Pod State](modules/12/lessons/02-check-workload-and-pod-state/README.md)
- [3. Read Logs and Previous Logs](modules/12/lessons/03-read-logs-and-previous-logs/README.md)
- [4. Trace Service and Endpoint Paths](modules/12/lessons/04-trace-service-and-endpoint-paths/README.md)
- [5. Use Ephemeral Debugging Carefully](modules/12/lessons/05-use-ephemeral-debugging-carefully/README.md)
- [6. Milestone 10: Troubleshoot a Seeded Incident](modules/12/lessons/06-milestone-10-troubleshoot-a-seeded-incident/README.md)

### 13. Releases, Rollouts and Rollbacks

- [1. Image Tags and Immutable Releases](modules/13/lessons/01-image-tags-and-immutable-releases/README.md)
- [2. Apply a Rolling Update](modules/13/lessons/02-apply-a-rolling-update/README.md)
- [3. Pause, Resume and Observe Status](modules/13/lessons/03-pause-resume-and-observe-status/README.md)
- [4. Detect a Bad Release](modules/13/lessons/04-detect-a-bad-release/README.md)
- [5. Rollback and Verify](modules/13/lessons/05-rollback-and-verify/README.md)
- [6. Milestone 11: Test the Rollback Procedure](modules/13/lessons/06-milestone-11-test-the-rollback-procedure/README.md)

### 14. Automation, CI and Final Handover

- [1. Build and Test in CI](modules/14/lessons/01-build-and-test-in-ci/README.md)
- [2. Scan Images and Manifests](modules/14/lessons/02-scan-images-and-manifests/README.md)
- [3. Push and Promote Immutable Images](modules/14/lessons/03-push-and-promote-immutable-images/README.md)
- [4. Deploy with a Controlled Job](modules/14/lessons/04-deploy-with-a-controlled-job/README.md)
- [5. Automate Rollout and Rollback Gates](modules/14/lessons/05-automate-rollout-and-rollback-gates/README.md)
- [6. Project 12: Deploy, Troubleshoot and Hand Over](modules/14/lessons/06-project-12-deploy-troubleshoot-and-hand-over/README.md)
