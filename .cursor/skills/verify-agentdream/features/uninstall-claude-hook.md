# uninstall-claude-hook

`agentdream uninstall-claude-hook` removes the agentdream hook from Claude Code settings.

## Sub-features

- `hook-uninstall-project` removes a hook that install wrote.
- `hook-uninstall-missing` still exits 0 when no hook is present, and says so.

## How to get to it (user POV)

- Run `agentdream uninstall-claude-hook`.
- Add `--user`, `--local`, or `--settings`.

## Driving it with agentdream CLI

Preconditions:

- A temp project under `VERIFY_WORK` already has the hook installed.

- **Uninstall.** Run `drive.sh -- agentdream uninstall-claude-hook`. Exit code `0`. The settings file no longer contains the agentdream hook command.
- **Proof.** Keep the settings file after uninstall.

## Gotchas

- Match the scope used at install time. A project install is not removed by `--user`.
