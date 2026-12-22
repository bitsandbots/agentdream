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

agentdream is a Python package (0.2.0 or newer), [published on PyPI](https://pypi.org/project/agentdream/).
If it is not installed, Claude asks first and installs it only if you agree. You can also do it
yourself: `uv tool install agentdream` or `pip install agentdream`. The plugin itself holds no scripts.

It is made for Claude Code: it reads session files and memory from your disk, which claude.ai chats
do not have.

## What it reads and sends

It reads this project's memory files and Claude Code session files. The default backend is a set of
rules that runs on your machine: no model, no network. Another backend sends redacted excerpts to the
model provider you choose. Results are written to `.agentdream/` in the project. Your
memory files change only when you accept a dream, or if you set up automatic dreams with updates turned
on. A backup is made first either way.

## What it does not do

The plugin adds no hooks, so nothing runs unless you ask. Dreams after every few sessions are
opt-in: ask Claude to set up automatic dreams.

The skill is generated from `src/agentdream/skill/SKILL.md` by `scripts/build_plugin.py`; edit the
source, not the copy here.
