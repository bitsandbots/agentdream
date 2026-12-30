# status

`agentdream status` shows one job, or the latest job when no id is given.

## Sub-features

- `status-id` prints the named job.
- `status-latest` prints the latest job when jobs exist.
- `status-json` prints the job as JSON.
- `status-empty` prints `no dream jobs yet` and exits 1.

## How to get to it (user POV)

- Run `agentdream status`.
- Run `agentdream status <job-id>`.
- Add `--json`.

## Driving it with agentdream CLI

Preconditions:

- A completed demo or dream job exists, or the jobs dir is empty for the empty case.

- **Named job.** After a demo in `$VERIFY_WORK/demo`, run `drive.sh -- agentdream status <job-id> --jobs-dir "$VERIFY_WORK/demo/.agentdream/jobs"`. Exit code `0`. Stdout contains the job id and `completed`.
- **JSON.** Repeat with `--json`. Exit code `0`. Stdout parses as JSON.
- **Empty.** Run `drive.sh -- agentdream status --jobs-dir "$VERIFY_WORK/empty-jobs"`. Exit code `1`. Combined output contains `no dream jobs yet`.
- **Proof.** Keep stdout and the exit code.

## Gotchas

- With no jobs, `status` exits 1. `list` on an empty jobs dir exits 0 and prints `no dream jobs`.
