# pending

`agentdream pending` lists staged changes that still wait for review. `--dismiss` stops announcing them. They can still be accepted.

## Sub-features

- `pending-empty` prints `nothing is waiting for review`.
- `pending-list` prints waiting job ids and operation summaries.
- `pending-json` prints JSON.
- `pending-dismiss` marks waiting jobs dismissed.

## How to get to it (user POV)

- Run `agentdream pending`.
- Add `--json` or `--dismiss`.

## Driving it with agentdream CLI

Preconditions:

- Doctor reports ok.

- **Empty.** Run `drive.sh -- agentdream pending --jobs-dir "$VERIFY_WORK/empty-jobs"`. Exit code `0`. Stdout contains `nothing is waiting for review`.
- **After dream.** Run a dry-run dream, then `pending --jobs-dir` for that jobs dir. Exit code `0`. Stdout contains the job id.
- **Dismiss.** Run `pending --dismiss --jobs-dir ...`. Exit code `0`. A later `pending` no longer announces that job. `list` still shows it.
- **Proof.** Keep stdout before and after dismiss.

## Gotchas

- Dismiss does not discard the staged store.
- Pending uses the default jobs dir when `--jobs-dir` is omitted. Demo jobs need the demo jobs dir.
