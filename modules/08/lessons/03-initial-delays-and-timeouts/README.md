# 3. Initial Delays and Timeouts

[Course index](../../../../README.md)

## Learning objective

Tune probe thresholds, periods and failure windows for slow startup without hiding real faults.

## Materials

- [probe-timing-too-short.yaml](resources/01-probe-timing-too-short.yaml) — Reproduce a startup window that is shorter than the deliberate application delay.
- [probe-timing.yaml](resources/02-probe-timing.yaml) — Record the corrected startup budget while retaining shorter readiness and liveness checks.

## Check your understanding

The probe window accounts for startup while still exposing a genuine failure.

## Next lesson

Next, help the app finish work during replacement.
