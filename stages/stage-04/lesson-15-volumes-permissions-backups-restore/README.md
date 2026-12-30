# Lesson 15: Volumes in Practice — Permissions, Backups, Restore and docker volume Commands (2027)

**Stage 4:** Docker Networking and Storage (2027)  
**Instructor:** Emmanuel Corels · **Academy:** [Emmanuel Corels Academy](https://www.emmanuelcorels.com)

## What You Build & Prove in This Lesson
1. Reproduce and fix `Permission denied` when a hardened non-root container (`--user 1000:1000`) writes to a fresh root-owned named volume.
2. Back up a named volume into a portable `.tar.gz` archive using an ephemeral Alpine helper mounting the source volume `readonly`.
3. Restore the archive into a brand-new volume (`catalog-db-restored`) and verify both numeric UID `1000:1000` ownership and exact file contents.
4. Label critical volumes (`env=prod`, `keep=true`), filter with `docker volume ls --filter`, and audit real byte usage with `docker system df -v`.
5. Prove that Docker refuses to delete volumes attached to stopped containers, then prune unused volumes safely with `docker volume prune -a -f --filter label!=keep=true`.

## Files in This Folder
- `backup-policy.conf` — sample volume operations policy reference
- `Lesson_15_Cheat_Sheet.pdf` — 1-page printable quick reference

See [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md#lesson-15-volumes-in-practice-permissions-backups-restore-and-docker-volume-commands) for every command with line-by-line explanations.
