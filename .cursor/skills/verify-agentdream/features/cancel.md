# cancel

`agentdream cancel` requests cancellation of a job. On a job that already finished, it still exits 0 and prints the current status.

## Sub-features

- `cancel-finished` requests cancel on a completed job.
- `cancel-missing` exits 2 for an unknown job.

## How to get to it (user POV)

- Run `agentdream cancel <job-id>`.

## Driving it with agentdream CLI

Preconditions:

- A completed job id is known.

- **Finished job.** Run `drive.sh -- agentdream cancel <job-id> --jobs-dir ...`. Exit code `0`. Stdout contains `cancel requested` and the job id.
- **Missing.** Run `drive.sh -- agentdream cancel no-such-job --jobs-dir ...`. Exit code `2`.
- **Proof.** Keep stdout and the exit code.

## Gotchas

- A completed job does not become `canceled`. Read the status in the printed line.
