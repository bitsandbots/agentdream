# accept

`agentdream accept` applies a completed dream. It backs up the original store first. Insights stay staged unless `--include-insights` is set or `--only` names them.

## Sub-features

- `accept-all` applies every operation except insights.
- `accept-only` applies the named operation ids.
- `accept-types` applies only the named operation types.
- `accept-insights` applies insights when `--include-insights` is set.
- `accept-to` writes the result to another path and leaves the original store alone.

## How to get to it (user POV)

- Run `agentdream accept <job-id>`.
- Run `agentdream accept <job-id> --only correct-2ec6281c`.
- Run `agentdream accept <job-id> --types merge,replace --min-confidence 0.75`.
- Run `agentdream accept <job-id> --include-insights`.

## Driving it with agentdream CLI

Preconditions:

- A fresh demo copy exists at `$VERIFY_WORK/demo`.
- Hash `$VERIFY_WORK/demo/memory` before accept.
- Job id is known. Demo jobs need `--jobs-dir "$VERIFY_WORK/demo/.agentdream/jobs"`.

- **Partial accept.** Run `drive.sh -- agentdream accept <job-id> --only correct-2ec6281c --jobs-dir ...`. Exit code `0`. `memory/MEMORY.md` contains `south of the gym`.
- **Restore afterwards.** Run restore and confirm `north of the gym` is back. See [restore](./restore.md).
- **Default accept.** On a fresh demo job, run `accept <job-id>` with no `--only`. Exit code `0`. Stdout contains `insights left staged`.
- **Include insights.** Run `accept <job-id> --include-insights`. Exit code `0`. The insight notes appear in the store.
- **Proof.** Keep the before hash, the after-accept file excerpt, and the restore hash.

## Gotchas

- Default accept skips insights. A test that expects insight notes after a plain accept will fail.
- `--only` and `--exclude` take comma-separated ids.
- Accept refuses to run if the store changed since the dream, unless `--force` is set.
