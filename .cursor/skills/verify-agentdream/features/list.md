# list

`agentdream list` lists dream jobs.

## Sub-features

- `list-empty` prints `no dream jobs` and exits 0.
- `list-jobs` prints one summary line per job.
- `list-json` prints a JSON array.

## How to get to it (user POV)

- Run `agentdream list`.
- Add `--json`.
- Add `--jobs-dir` when jobs are not in the default location.

## Driving it with agentdream CLI

Preconditions:

- Doctor reports ok.

- **Empty.** Run `drive.sh -- agentdream list --jobs-dir "$VERIFY_WORK/empty-jobs"`. Exit code `0`. Stdout contains `no dream jobs`.
- **After demo.** Run a demo, then `drive.sh -- agentdream list --jobs-dir "$VERIFY_WORK/demo/.agentdream/jobs"`. Exit code `0`. Stdout contains the job id.
- **JSON.** Repeat with `--json`. Exit code `0`. Stdout parses as a JSON array.
- **Proof.** Keep stdout.

## Gotchas

- Demo jobs live under the demo directory. Pass `--jobs-dir`.
