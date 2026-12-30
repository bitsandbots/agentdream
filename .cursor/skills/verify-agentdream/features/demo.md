# demo

`agentdream demo` copies a bundled example into a new folder, runs a dry-run dream, and prints the proposed changes with transcript citations.

## Sub-features

- `demo-default` copies the example into a new temp directory and prints a summary.
- `demo-dir` copies the example into `--dir` when that path is new or empty.
- `demo-full` prints the full report.
- `demo-refuse` refuses a non-empty `--dir` and leaves existing files alone.

## How to get to it (user POV)

- Run `agentdream demo`.
- Run `agentdream demo --dir <empty-or-new-path>`.
- Run `agentdream demo --full`.

## Driving it with agentdream CLI

Preconditions:

- Doctor reports ok.
- `VERIFY_WORK/demo` does not exist.

- **Default demo.** Run `drive.sh -- agentdream demo --dir "$VERIFY_WORK/demo"`. Exit code `0`. Stdout contains `Nothing has been changed` and `correct-2ec6281c`.
- **Input unchanged.** Hash `$VERIFY_WORK/demo/memory` after the demo. The notes still contain `north of the gym`.
- **Full report.** Run `drive.sh -- agentdream demo --full --dir "$VERIFY_WORK/demo-full"`. Exit code `0`. Stdout starts with `# Dream report`.
- **Refuse non-empty dir.** Create `$VERIFY_WORK/busy/keep.txt`, then run `drive.sh -- agentdream demo --dir "$VERIFY_WORK/busy"`. Exit code `2`. Stderr contains `not an empty directory`. `keep.txt` is still there.
- **Proof.** Save the demo stdout and the memory hash under the evidence directory.

## Gotchas

- `--dir` must be new or empty. Reusing a previous demo directory fails.
- Demo writes jobs under `<dir>/.agentdream/jobs`, not under the default jobs dir.
- If `AGENTDREAM_HOME` is set, the printed hints include `--jobs-dir`.
