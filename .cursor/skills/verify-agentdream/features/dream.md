# dream

`agentdream dream` reads a memory store and session transcripts, writes a staged store and a report, and leaves the input store unchanged unless `--apply` is set.

## Sub-features

- `dream-dry` stages a new store and prints the job id.
- `dream-json` prints the job as JSON.
- `dream-apply` accepts the dream after it completes, leaving insights staged.
- `dream-missing-memory` exits 2 when no memory store is given.

## How to get to it (user POV)

- Run `agentdream dream --memory ./memory --sessions "./logs/*.jsonl"`.
- Add `--json` for machine-readable output.
- Add `--apply` to accept right away, except insights.

## Driving it with agentdream CLI

Preconditions:

- Copy `examples/memory` and `examples/sessions` into `$VERIFY_WORK/dream/`.
- Hash `$VERIFY_WORK/dream/memory` before the run.

- **Dry run.** Run `drive.sh -- agentdream dream --memory "$VERIFY_WORK/dream/memory" --sessions "$VERIFY_WORK/dream/sessions" --jobs-dir "$VERIFY_WORK/dream/jobs"`. Exit code `0`. Stdout contains `dry run: nothing applied`.
- **Hash check.** Hash the memory tree again. The digest matches the pre-run digest.
- **JSON.** Repeat with `--json`. Exit code `0`. Stdout parses as JSON and contains `"status": "completed"`.
- **Missing memory.** Run `drive.sh -- agentdream dream`. Exit code `2`. Stderr contains `no memory store`.
- **Proof.** Keep the job id, report path, and both hashes.

## Gotchas

- `--sessions` takes one or more paths. Quote globs.
- A failed dream exits `1` and prints `error:` without a traceback.
- `--apply` still leaves insights staged.
