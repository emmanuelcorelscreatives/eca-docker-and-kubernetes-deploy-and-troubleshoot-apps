# Lesson 14: Bind Mounts, Named Volumes and tmpfs — Where Container Data Really Lives (2027)

**Stage 4:** Docker Networking and Storage (2027)  
**Instructor:** Emmanuel Corels · **Academy:** [Emmanuel Corels Academy](https://www.emmanuelcorels.com)

## What You Build & Prove in This Lesson
1. Prove that files written inside a container without a mount land in the ephemeral writable layer (`docker diff`) and disappear permanently on `docker rm`.
2. Mount a host configuration directory with `--mount type=bind` for live two-way sync, then enforce `readonly` protection.
3. Create and inspect a Docker-managed named volume (`catalog-data`) and prove data survives container destruction and replacement.
4. Mount a size-capped `tmpfs` RAM directory (`tmpfs-size=16m`), prove files never touch the writable layer, and verify RAM wipes clean on container restart.
5. Prove why explicit `--mount` syntax fails fast on missing host bind paths instead of silently creating empty directories, then clean up volumes cleanly.

## Files in This Folder
- `app-config/settings.env` — sample host configuration file for bind mount and read-only demos
- `Lesson_14_Cheat_Sheet.pdf` — 1-page printable quick reference

See [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md#lesson-14-bind-mounts-named-volumes-and-tmpfs-where-container-data-really-lives) for every command with line-by-line explanations.
