# install-claude-hook

`agentdream install-claude-hook` writes an opt-in Claude Code hook into settings. Default scope is the project `.claude/settings.json`.

## Sub-features

- `hook-install-project` writes the project settings file.
- `hook-install-safe` sets `--safe` auto-apply limits.
- `hook-install-needs-apply` exits 2 when `--apply-types` is used without `--apply` or `--safe`.

## How to get to it (user POV)

- Run `agentdream install-claude-hook` in a project.
- Add `--user`, `--local`, `--safe`, `--apply`, `--every`, or `--settings`.

## Driving it with agentdream CLI

Preconditions:

- `cd` into a temp project under `VERIFY_WORK`. Never install into the real user settings.

- **Project install.** Run `drive.sh -- agentdream install-claude-hook`. Exit code `0`. `.claude/settings.json` exists and mentions agentdream.
- **Safe mode.** On a fresh temp project, run `install-claude-hook --safe`. Exit code `0`. Stdout contains `merge, replace` and `confidence >= 0.75`.
- **Needs apply.** Run `install-claude-hook --apply-types merge`. Exit code `2`.
- **Proof.** Keep the settings file copy and stdout.

## Gotchas

- `--user` writes `~/.claude/settings.json`. Do not use `--user` in verification.
- Default mode is dry run. `--apply` applies dreams automatically.
