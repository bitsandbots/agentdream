# hook

`agentdream hook` is the Claude Code hook entry point. It reads hook JSON on stdin and always exits 0, including on bad arguments.

## Sub-features

- `hook-empty` exits 0 when stdin is empty or invalid.
- `hook-notice` with `--notice` only reports waiting staged changes.
- `hook-run` accepts a SessionEnd-style payload and exits 0.

## How to get to it (user POV)

- Claude Code invokes `agentdream hook` from settings.
- A user can run `agentdream hook --notice` at session start.

## Driving it with agentdream CLI

Preconditions:

- Work in a temp project directory under `VERIFY_WORK`.
- Do not install into the developer's real `~/.claude`.

- **Always zero.** Run `drive.sh -- agentdream hook` with empty stdin. Exit code `0`.
- **Bad args.** Run `drive.sh -- agentdream hook --not-a-flag`. Exit code `0`.
- **Notice.** Run `drive.sh -- agentdream hook --notice` with a small JSON object on stdin. Exit code `0`.
- **Proof.** Keep the exit code. A non-zero hook exit would block Claude Code.

## Gotchas

- `hook-worker` is an internal subcommand. It is hidden from `--help`. Do not treat it as a user action.
- Hook dreams write under the project `.agentdream/` directory. Keep that inside `VERIFY_WORK`.
