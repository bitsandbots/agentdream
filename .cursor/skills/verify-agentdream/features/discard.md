# discard

`agentdream discard` throws away a dream's staged output. The input store stays unchanged. A later accept of that job fails.

## Sub-features

- `discard-ok` discards a completed dry-run job.
- `discard-blocks-accept` makes a later accept fail.
- `discard-missing` exits 2 for an unknown job.

## How to get to it (user POV)

- Run `agentdream discard <job-id>`.

## Driving it with agentdream CLI

Preconditions:

- A completed dry-run job exists.
- Hash the input store before discard.

- **Discard.** Run `drive.sh -- agentdream discard <job-id> --jobs-dir ...`. Exit code `0`. Stdout contains `discarded`.
- **Store unchanged.** Hash the input store. The digest matches.
- **Accept fails.** Run `accept` on the same job. Exit code `2`.
- **Proof.** Keep the discard stdout, the hash, and the failed accept stderr.

## Gotchas

- Discard removes staged output. It does not undo an accept. Use `restore` after an accept.
