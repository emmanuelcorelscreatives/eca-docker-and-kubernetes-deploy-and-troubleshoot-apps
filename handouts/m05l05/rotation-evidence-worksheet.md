# M05L05 — Audit rotation evidence without changing a credential

## Inputs and setup

Read the [preserved original lab](../../modules/05/lessons/05-rotate-a-local-credential/resources/01-Local-PostgreSQL-credential-rotation-lab.txt)
and the [M05L04 delivery decision sheet](../m05l04/delivery-decision-sheet.md).
Use a text editor or paper only. No password, `.env` file, Docker, database,
network connection, or API is needed for this worksheet. The original commands
are reference material, not steps to execute here. No replacement Compose
file or credential is needed: reuse the original as a reading input.

The standalone example uses `db` and `app`, `postgres:17-alpine`, role
`app_user`, database `appdb`, and named volume `db_data`. Its `app` is a psql
loop opening a fresh connection every ten seconds, not the Catalog HTTP service.
Both initial password settings are interpolated from **`.env` beside
`compose.yaml`**. The narration's “local.env” wording does not mean a file
literally named `local.env`. The accompanying lab specifies `.env`; record that
spelling. Ignore/protect it and never include its contents in evidence. In an
independently authorized learner lab, an exported `DB_PASSWORD` shell variable
can override `.env` interpolation; a file edit alone does not establish the
resolved input. Do not dump resolved Compose configuration containing passwords.

## Exercise: two sides and fresh-connection results

Use `A` and `B` strictly as state labels, **not example passwords**. Assume
A and B differ, password authentication applies to the same network/role/database,
and each result below refers to a new connection after the stated transition.
Cover the last three columns and predict the states before comparing. These conditions are
reasoning assumptions, not a modeled or measured PostgreSQL authentication test.

| Stage | Database accepts | Running app uses | Expected fresh app connection |
| --- | --- | --- | --- |
| Established initial baseline | A | A | succeeds |
| Server-side password changed, app not updated | B | A | fails |
| `.env` changed, app container not recreated | B | A | fails |
| Existing app container merely restarted | B | A | fails |
| Only app recreated with new resolved input | B | B | succeeds |

**Worked solution:** The environment is captured for the container. Editing the
file or restarting that same container does not load the new Compose input.
The narrated app-only recreation supplies the new environment while retaining
the database and its volume. Merely changing the database container's bootstrap
`POSTGRES_PASSWORD` also does not change a role on an initialized volume. The
interactive server-side password change and dependent-app input update are
separate transitions. Existing authenticated sessions are not invalidated just
because later password authentication changes; fresh connections matter.

### Interpretation gates and concrete failure distinctions

1. Before considering any rotation, require a successful baseline connection
   on the intended path and an original-password query returning `1`. The
   example has dependency start ordering, not a health-aware readiness wait;
   `up -d` completion is not readiness. Initial `FAILED` can mean the database
   is still starting, not that a credential was rejected. No valid baseline
   means no evidence that a later change caused a failure.
2. After an independently performed transition, a fresh app success is one
   signal, not complete evidence. The loop's historical `OK` line might precede
   the change. Identify the current app instance and observation time; a tail
   containing old lines is not proof of post-change success. Ten seconds is the
   attempt interval, not a timeout or a rotation-completion guarantee.
3. Keep the original direct-query path: app container → TCP host `db` →
   `app_user` / `appdb`, with an interactive password prompt and a fresh query.
   Expected final results are new-label B returns `1`, old-label A receives
   **password authentication rejection**, plus the current app connects.
   A connection timeout, DNS error, missing psql client, or authorization error
   is not evidence that A is invalid. A query returning `1` with A fails the
   old-credential rejection gate. Do not print either credential to diagnose it.
4. Keep data identity and volume intact. Removing the volume could initialize
   a new database and hide a failed rotation; it is not a correction for this
   exercise. Do not carry out reset, recreation, rotation or cleanup here.

## Map the limits onto Catalog

Catalog uses `postgres` / `app`, `appuser` / `appdb`, and `pgdata` in Compose;
Kubernetes uses `postgres-auth` and `POSTGRES_PASSWORD` in `app-lab`.
The app's environment contains `DB_PASSWORD_FILE`, not a password-valued
`DB_PASSWORD`. `Store.connection` reads the mounted file for every fresh
connection, while the narrated standalone loop uses its captured environment.
Thus the standalone `.env` + recreate recipe is not a drop-in Catalog rotation
procedure. The current Catalog Postgres bootstrap role is still lab-only, not
a least-privilege production identity. A changed mounted file neither changes
the database role nor proves the next authenticated connection succeeds.
Use the M05L04 sheet for delivery/reload distinctions; this worksheet adds no
Catalog rotation commands or Secret update instructions.

## Evidence record (all runtime fields start NOT RUN)

- Fixture identity, project and data ownership: ______
- Intended input file/path and override check, without values: ______
- Baseline current-instance success and fresh original query: NOT RUN ______
- Server-side transition / application input transition: NOT RUN ______
- Current app-instance fresh success: NOT RUN ______
- New-label fresh query `1`: NOT RUN ______
- Old-label fresh password-authentication rejection: NOT RUN ______
- Data/volume retained, actual observation time and error class: NOT RUN ______

Completing the table is reasoning evidence only. It does not establish that
rotation, authentication, readiness, input resolution, or permissions worked on
any system.
