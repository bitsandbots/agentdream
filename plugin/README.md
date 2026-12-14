# agentdream plugin for Claude Code

Adds the `/agentdream:dream` skill: Claude finds this project's memory (`CLAUDE.md` or the memory
folder) and recent sessions, runs a dry-run dream with [agentdream](https://agentdream.dev), walks you
through what it would change, and applies only what you approve.

## Install

In Claude Code:

```
/plugin marketplace add mvplab-ai/agentdream
/plugin install agentdream@agentdream
```

Then type `/agentdream:dream`, or ask Claude to clean up its memory. To see what a dream does first,
ask it to run the agentdream demo.

## What it needs

agentdream is a Python package. The plugin's launcher (`scripts/agentdream`) uses it if it is
installed; otherwise it runs it through `uvx` or `pipx`, and the first run downloads it from PyPI. If
you have none of these, install it with `pip install agentdream`.

## What it does not do

The plugin adds no hooks, so nothing runs unless you ask. Dreams after every few sessions are
opt-in: ask Claude to set up automatic dreams, which needs agentdream installed permanently
(`uv tool install agentdream` or `pip install agentdream`).

The skill is generated from `src/agentdream/skill/SKILL.md` by `scripts/build_plugin.py`; edit the
source, not the copy here.
