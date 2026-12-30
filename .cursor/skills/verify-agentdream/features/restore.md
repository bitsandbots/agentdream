# restore

`agentdream restore` puts back the backup an accept made. After restore, the store bytes match the pre-accept store.

## Sub-features

- `restore-ok` restores the original store after accept.
- `restore-to` writes the backup to another path.
- `restore-missing` exits 2 when the job has no backup.

## How to get to it (user POV)

- Run `agentdream restore <job-id>`.
- Add `--to <path>` to restore somewhere else.

## Driving it with agentdream CLI

Preconditions:

- Hash the store, accept a demo job, and confirm the store changed.

- **Restore.** Run `drive.sh -- agentdream restore <job-id> --jobs-dir ...`. Exit code `0`. Stdout contains `restored`.
- **Bytes match.** Hash the store. The digest matches the pre-accept digest. `MEMORY.md` contains `north of the gym`.
- **Proof.** Keep both hashes.

## Gotchas

- Restore needs a prior accept that made a backup. `--no-backup` on accept leaves nothing to restore.
- Demo jobs need `--jobs-dir` pointing at the demo jobs directory.
