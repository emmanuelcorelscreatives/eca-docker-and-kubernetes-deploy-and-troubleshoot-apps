# Stage 10, Lesson 52 — StatefulSets with Persistent Storage: Run PostgreSQL Reliably on Kubernetes

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 10 — Storage, Scheduling, Quotas, Scaling and Rollbacks (2027)  
**Tools verified:** kubectl, kind cluster `fluency`, Kubernetes v1.37.0, postgres:17, local-path provisioner

## What You Practice in This Lesson

1. **Headless Service:** `postgres` has cluster IP None, and DNS returns the address of each ordinal.
2. **Stable names:** The StatefulSet creates `postgres-0` and `postgres-1`.
3. **volumeClaimTemplates:** Each ordinal gets its own claim, `data-postgres-0` and `data-postgres-1`.
4. **Secret and readiness:** The Secret supplies the database user, password and database name. The readiness probe runs `pg_isready`.
5. **Data survives Pod deletion:** `catalog-orders-v1` is still present after `postgres-0` is deleted and recreated.
6. **Scaling:** Scaling to 3 creates `postgres-2`. Scaling down to 1 leaves the extra claims Bound. Scaling back to 2 reattaches `postgres-1` to `data-postgres-1`.
7. **Update strategy:** The StatefulSet uses RollingUpdate.
8. **Failures:** A wrong password over the stable DNS name fails authentication. A StatefulSet that names StorageClass `fast-missing` leaves its claim and Pod Pending.

## Setup

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-10/lesson-52
```

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 52 cheat sheet](Lesson_52_Cheat_Sheet.pdf).
