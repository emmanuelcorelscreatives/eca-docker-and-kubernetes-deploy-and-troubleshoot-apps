# M04L06 — Catalog acceptance record (replacement handout)

Follow [the recipe](catalog-stack-recipe.md). Fill every result with PASS, FAIL
or NOT RUN, plus a private evidence path. Blank/expected text is not a pass.
This record replaces the reset-dependent original checklist for Catalog.

- Source revision and clean/modified status: ______
- Learner machine, date, Docker / Compose versions: ______
- Dedicated Compose project / loopback port: ______
- Existing project/volume discovery and ownership decision: ______
- Credential file reused or first-created (no value or contents): ______

| Gate | Expected / evidence | Actual status and private path |
| --- | --- | --- |
| Model | config exit 0; app + postgres; default network; pgdata | ______ |
| Isolation | app bound to 127.0.0.1 chosen port; no database host port | ______ |
| Runtime | up wait exit 0; both services healthy | ______ |
| Before health | HTTP 200, body `ready` | ______ |
| First seed | only initial setup; exact seed verification line | ______ |
| Before user path | JSON title Catalog, sample Milestone 2 sample | ______ |
| Before sentinel | exact `release-sentinel-v1` | ______ |
| Replacement | app IDs differ; database ID unchanged | ______ |
| After health | HTTP 200, body `ready` | ______ |
| After fixtures | verification succeeds without reseeding | ______ |
| After readback | Catalog and sentinel byte comparisons exit 0 | ______ |
| New terminal | same project/port and original file; routine checks pass | ______ |
| Safe stop | compose stop, no volume deletion | ______ |

Every executed failure: command, time, sanitized output, hypothesis, smallest
correction, repeat check: ______

Limits: this exercise demonstrates app-container replacement with a retained
datastore. Database-Pod replacement, logical backup/restore, Kubernetes, hosted
CI and public delivery are NOT RUN unless separately measured. Do not transfer
old demonstration success claims into this record. There is no reset gate.
