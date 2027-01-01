# Stage 10, Lesson 54 — ResourceQuotas and LimitRanges: Fair Sharing and Defaults per Namespace

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 10 — Storage, Scheduling, Quotas, Scaling and Rollbacks (2027)  
**Tools verified:** kubectl, kind cluster `fluency`, Kubernetes v1.37.0, catalog-api:3.2.0

## What You Practice in This Lesson

1. **LimitRange defaults:** `catalog-defaulted` omits resources, and `catalog-limits` writes requests of 100m CPU and 64Mi memory, and limits of 200m CPU and 128Mi memory.
2. **ResourceQuota usage:** `catalog-quota` records used against hard. After `catalog-defaulted`, pods used is 1 of 3.
3. **Usage grows:** after `catalog-small`, pods used is 2 of 3, CPU requests used are 200m of 500m, and memory requests used are 128Mi of 256Mi.
4. **Quota exceeded:** `catalog-over-quota` is forbidden because its CPU and memory requests would pass the hard quota.
5. **Below the minimum:** `catalog-below-min` is forbidden because its requests are below the LimitRange minimum of 50m CPU and 32Mi memory.
6. **Pod count:** `catalog-third` makes pods 3 of 3, and `catalog-fourth` is forbidden because the Pod count is already full.

A quota rejection and a LimitRange rejection both happen at admission. The rejected Pod is never created, so it does not stay Pending.

## Setup

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-10/lesson-54
```

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 54 cheat sheet](Lesson_54_Cheat_Sheet.pdf).
