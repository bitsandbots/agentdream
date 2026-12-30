# install-claude-skill

`agentdream install-claude-skill` adds the `/dream` skill to Claude Code at `.claude/skills/dream`.

## Sub-features

- `skill-install-project` writes `.claude/skills/dream`.
- `skill-install-force` replaces a `/dream` skill that is not agentdream's when `--force` is set.

## How to get to it (user POV)

- Run `agentdream install-claude-skill`.
- Add `--user` for `~/.claude/skills`.
- Add `--force` to replace a foreign `/dream` skill.

## Driving it with agentdream CLI

Preconditions:

- Work in a temp project under `VERIFY_WORK`. Do not use `--user`.

- **Install.** Run `drive.sh -- agentdream install-claude-skill`. Exit code `0`. `.claude/skills/dream/SKILL.md` exists.
- **Proof.** Keep the installed `SKILL.md` path and stdout.

## Gotchas

- `--user` writes under the real home directory. Do not use it in verification.
- Restart a running Claude Code session to pick up the skill. That step is outside this CLI proof.
