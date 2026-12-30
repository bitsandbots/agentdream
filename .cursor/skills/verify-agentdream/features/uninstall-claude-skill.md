# uninstall-claude-skill

`agentdream uninstall-claude-skill` removes the `/dream` skill that agentdream installed.

## Sub-features

- `skill-uninstall-project` removes `.claude/skills/dream` after install.

## How to get to it (user POV)

- Run `agentdream uninstall-claude-skill`.
- Add `--user` for the user skills directory.

## Driving it with agentdream CLI

Preconditions:

- The temp project already has the skill installed.

- **Uninstall.** Run `drive.sh -- agentdream uninstall-claude-skill`. Exit code `0`. `.claude/skills/dream` is gone.
- **Proof.** Keep the directory listing after uninstall.

## Gotchas

- Match the scope used at install time.
