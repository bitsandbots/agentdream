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
installed. Otherwise it runs it through `uvx` or `pipx`, which **download the
[agentdream package](https://pypi.org/project/agentdream/) from PyPI** on first use and run it on your
machine. To avoid that, install the version you want first (`pip install agentdream`). If you have none
of these, the launcher prints how to install it and stops.

It is made for Claude Code: it reads session files and memory from your disk, which claude.ai chats
do not have.

## What it reads and sends

It reads this project's memory files and Claude Code session files. The default backend is a set of
rules that runs on your machine: no model, no network. Another backend sends redacted excerpts to the
model provider you choose. Results are written to `.agentdream/` in the project.

## What it does not do

The plugin adds no hooks, so nothing runs unless you ask. Dreams after every few sessions are
opt-in: ask Claude to set up automatic dreams, which needs agentdream installed permanently
(`uv tool install agentdream` or `pip install agentdream`).

The skill is generated from `src/agentdream/skill/SKILL.md` by `scripts/build_plugin.py`; edit the
source, not the copy here.
