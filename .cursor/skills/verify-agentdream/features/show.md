# show

`agentdream show` prints a job report. `--diff` prints only the diff. `--json` prints `report.json`.

## Sub-features

- `show-md` prints `report.md`.
- `show-diff` prints only the diff.
- `show-json` prints `report.json`.
- `show-missing` exits 2 for an unknown job id.

## How to get to it (user POV)

- Run `agentdream show <job-id>`.
- Add `--diff` or `--json`.

## Driving it with agentdream CLI

Preconditions:

- A completed demo job id is known.

- **Markdown.** Run `drive.sh -- agentdream show <job-id> --jobs-dir "$VERIFY_WORK/demo/.agentdream/jobs"`. Exit code `0`. Stdout starts with `# Dream report`.
- **Diff.** Repeat with `--diff`. Exit code `0`.
- **JSON.** Repeat with `--json`. Exit code `0`. Stdout parses as JSON.
- **Missing.** Run `drive.sh -- agentdream show no-such-job --jobs-dir "$VERIFY_WORK/demo/.agentdream/jobs"`. Exit code `2`.
- **Proof.** Keep the report excerpt that names the correction.

## Gotchas

- `show` needs a job id. Unlike `status`, it does not default to the latest job.
