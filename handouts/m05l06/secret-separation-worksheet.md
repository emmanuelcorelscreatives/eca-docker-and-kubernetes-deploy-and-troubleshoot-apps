# M05L06 — Secret separation: evidence scope before a verdict

## Setup and inputs

Read the [original review sheet](../../modules/05/lessons/06-milestone-3-prove-secret-separation/resources/01-secret-separation-review.txt),
[M05L04 delivery sheet](../m05l04/delivery-decision-sheet.md), and
[M05L05 rotation worksheet](../m05l05/rotation-evidence-worksheet.md).
Use paper or an editor; no credentials, scanner, image, logs, container or
network are required. Do not run the original live review/correction workflow
for this exercise. This worksheet is not a secret-discovery tool.

The saved narration distinguishes three surfaces: repository (working tree,
index and history), image actually in use (including earlier layers), and
bounded service logs. Its filename/history-entry/log-line candidates are not
confirmed disclosures. A variable reference is not an assigned credential;
a quiet scanner is not proof of absence. An untracked file can still be in a
build context; an ignore rule cannot erase tracked or historical contents.

## Exercise: classify synthetic review cards

No card contains a usable credential. For each card write what it establishes,
what it does not establish, and the next evidence needed. Do not invent a
PASS for an unmeasured surface.

| Card | Worked interpretation | Missing evidence / action boundary |
| --- | --- | --- |
| Source reads an environment variable named DB_PASSWORD | Name reference, not proof of disclosure | Privately review value handling; no value in notes |
| Git ignore rule matches .env | Rule exists for untracked additions | Check current index separately; history remains a separate scope |
| Git has no current tracked .env path | Current tracking result only | Other filenames and earlier commits not covered |
| .dockerignore excludes .env | Build-context exclusion rule exists | Does not establish old image contents or live image identity |
| A numbered history entry mentions password | Candidate build instruction | Redacted review of the actual relevant artifact; number is not a leak count |
| Corrected source no longer logs a connection URL | Source change only | Fresh corrected artifact and bounded fresh logs; old copies may remain |
| Injected credential variable is nonempty | Presence only | Does not prove authenticated use, health or user flow |
| Runtime field was never inspected | NOT RUN | Do not relabel as no finding |

A genuine exposure requires an authorized response: record only the surface,
location, redacted status and old-artifact scope; coordinate credential handling
and historical cleanup separately. This worksheet does not perform rotation,
untracking, rewriting history, rebuilding or log cleanup.

## Adjacent inventory and local-input clarification (M05L01/L02)

Read the preserved [inventory worksheet](../../modules/05/lessons/01-configuration-categories/resources/01-Configuration-inventory-worksheet.txt)
and [environment-file practice](../../modules/05/lessons/02-compose-environment-files/resources/01-Compose-environment-file-practice.txt)
as text rather than creating another service. In the narrated environment demo, `.env.example` names APP_MODE and
an empty APP_TOKEN; `.env` holds the local value. A `.env` file alone does not
inject values into a container: the example's explicit environment mapping is
the bridge. Required interpolation checks missing/empty input, not authentication.
An exported shell variable can override the file. Do not dump resolved config.

Predict the standalone demo outcomes without providing a token: absent or empty
APP_TOKEN with no override fails required interpolation; a nonempty input with
APP_MODE=development satisfies the intended local check; a nonempty override
for APP_MODE other than development can pass interpolation but fail the demo
assertion. The success line would indicate receipt of settings only. None of
these are observed Compose results.
The narration's compressed command spelling `git ls-files.env` is not a command
to copy: the intended passive check is a tracked-path query for `.env`; filename
and argument require separation. No Git mutation is required in this worksheet.

Classify these actual Catalog inputs on paper, without creating missing items.
A bundled public certificate and private key would need private-key handling;
no certificate fixture is required. Separate a retained source/setting from
a live container copy: the copy can be replaced without losing the source.

| Catalog item | Category / consumer | Lifetime and evidence boundary |
| --- | --- | --- |
| app/store.py, requirements.txt, Dockerfile | Code/build inputs | Reviewed source; new image needed for code changes |
| DB_HOST, DB_NAME, DB_USER | Ordinary config / app | Environment snapshots; addresses can still reveal context |
| DB_PASSWORD_FILE | Ordinary path / app | Path is not password contents; mounted file contents are sensitive |
| .secrets/db-password | Credential / app and PostgreSQL lab | Private file; do not print or classify as ordinary config |
| pgdata / database records | Generated durable state / PostgreSQL | Must survive intended replacement; image is not a backup |
| evidence and logs | Generated review records | Redact and define retention; not inherently safe to publish |

Catalog does not use the demo APP_TOKEN. It mounts a file-backed secret and
reads it per new connection. The original acceptance's password-valued env check
must not be copied literally: checking a nonempty DB_PASSWORD_FILE proves only
a path exists in configuration, not readable bytes or authentication. Review the
actual mount, consumer, read timing and permissions, without printing contents.
Static source review can support a design claim only. No live injection claim
is made here.

## Blank acceptance record

Source revision / reviewer / date: ______
Scope and surface reviewed: ______
Finding class: candidate / confirmed / no finding in stated scope / NOT RUN: ______
Location and redacted explanation (never value): ______
Correction required / separately authorized / not performed: ______
Old artifacts and revoked-vs-current exposure status: ______
Verification at original surface and exact limits: ______

Repository history scan: NOT RUN. Running-image identity/history: NOT RUN.
Bounded real logs: NOT RUN. Credential presence/readability: NOT RUN.
Health/authentication/user flow: NOT RUN. A completed reasoning worksheet is
not the original milestone's live acceptance or a whole-repository security audit.
