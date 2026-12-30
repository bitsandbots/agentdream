# schedule

`agentdream schedule` dreams automatically on idle, interval, or new-session triggers. `--once` checks triggers once and exits.

## Sub-features

- `schedule-once` runs one trigger check and exits.
- `schedule-missing-trigger` exits 2 when no trigger is given.
- `schedule-needs-memory` exits 2 when no memory store is configured.

## How to get to it (user POV)

- Run `agentdream schedule --every 30m --memory ./memory --sessions ./logs --once`.
- Omit `--once` to keep polling. Stop the process you started.

## Driving it with agentdream CLI

Preconditions:

- Copy example memory and sessions into `$VERIFY_WORK/sched/`.

- **Once.** Run `drive.sh -- agentdream schedule --once --every 1s --memory "$VERIFY_WORK/sched/memory" --sessions "$VERIFY_WORK/sched/sessions" --jobs-dir "$VERIFY_WORK/sched/jobs"`. Exit code `0`.
- **No trigger.** Run `drive.sh -- agentdream schedule --memory ... --sessions ...`. Exit code `2`. Stderr contains `give --every, --idle and/or --new-sessions`.
- **Proof.** Keep stdout. If a dream ran, hash the input store and confirm it is unchanged unless `--apply` was set.

## Gotchas

- Without `--once`, `schedule` stays in the foreground. Record the PID and stop that PID in cleanup.
- `--poll` defaults to 60s. Use `--once` for verification.
